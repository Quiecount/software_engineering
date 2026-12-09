from datetime import datetime, timedelta

from flask import Blueprint, g, request
from sqlalchemy import or_

from app import db
from app.models import OrderImage, OrderProgress, Rating, RepairOrder, User
from app.utils.auth_helper import login_required
from app.utils.auto_dispatch import is_order_timeout, try_auto_assign
from app.utils.order_no import generate_order_no
from app.utils.response import err, ok, page
from app.utils.upload import save_image

orders_bp = Blueprint('orders', __name__)

CATEGORIES = ('water', 'electric', 'furniture', 'door', 'network', 'other')


def _get_order_or_404(order_id):
    order = RepairOrder.query.get(order_id)
    if order is None:
        return None, err('工单不存在')
    return order, None


def _can_view(order):
    user = g.current_user
    if user.role == 'admin':
        return True
    if user.role == 'student':
        return order.student_id == user.id
    return order.worker_id == user.id


@orders_bp.route('', methods=['POST'])
@login_required(roles=['student'])
def create_order():
    data = request.get_json(silent=True) or {}
    category = data.get('category') or ''
    description = (data.get('description') or '').strip()
    if category not in CATEGORIES:
        return err('请选择报修类型')
    if not description:
        return err('请填写故障描述')

    user = g.current_user
    building = (data.get('building') or '').strip() or user.building
    room = (data.get('room') or '').strip() or user.room
    if not building or not room:
        return err('请填写楼栋号和房间号')

    order = RepairOrder(
        order_no=generate_order_no(),
        student_id=user.id,
        category=category,
        building=building,
        room=room,
        description=description,
        appointment=(data.get('appointment') or '').strip() or None,
        status='submitted',
    )
    db.session.add(order)
    db.session.flush()
    db.session.add(OrderProgress(order_id=order.id, status='submitted',
                                 operator_id=user.id, remark='学生提交报修工单'))
    # 自动派单：按类型匹配工种 + 区域就近 + 在手单量均衡
    auto_assigned = try_auto_assign(order)
    db.session.commit()
    message = '报修提交成功，系统已自动派发给「%s」' % order.worker.name if auto_assigned \
        else '报修提交成功，工单已进入工单池'
    return ok(order.to_dict(with_relations=True), message)


@orders_bp.route('', methods=['GET'])
@login_required()
def list_orders():
    user = g.current_user
    status = request.args.get('status') or None
    keyword = (request.args.get('keyword') or '').strip()
    scope = request.args.get('scope') or None
    page_no = max(int(request.args.get('page', 1) or 1), 1)
    page_size = min(int(request.args.get('page_size', 10) or 10), 50)

    query = RepairOrder.query
    if user.role == 'student':
        query = query.filter_by(student_id=user.id)
    elif user.role == 'worker':
        if scope == 'pool':
            query = query.filter(RepairOrder.status == 'submitted')
        else:
            query = query.filter_by(worker_id=user.id)
    if status:
        query = query.filter(RepairOrder.status == status)
    if keyword:
        like = '%%%s%%' % keyword
        query = query.filter(or_(RepairOrder.order_no.like(like),
                                  RepairOrder.building.like(like),
                                  RepairOrder.room.like(like),
                                  RepairOrder.description.like(like)))

    total = query.count()
    items = query.order_by(RepairOrder.created_at.desc()) \
        .offset((page_no - 1) * page_size).limit(page_size).all()
    result = []
    for o in items:
        item = o.to_dict(with_relations=True)
        item['is_timeout'] = is_order_timeout(o)
        if user.role == 'admin':
            # 拒单记录（去重）：提示管理员避免重复派单
            rejected = OrderProgress.query.filter_by(order_id=o.id, status='rejected') \
                .order_by(OrderProgress.created_at).all()
            seen = set()
            rejected_by = []
            for p in rejected:
                if p.operator_id in seen:
                    continue
                seen.add(p.operator_id)
                reason = (p.remark or '').replace('维修人员拒单，原因：', '') \
                    .replace('。工单退回工单池', '')
                rejected_by.append({'worker_id': p.operator_id,
                                   'worker_name': p.operator.name if p.operator else None,
                                   'reason': reason})
            item['rejected_by'] = rejected_by
        result.append(item)
    return ok(page(result, total, page_no, page_size))


@orders_bp.route('/<int:order_id>', methods=['GET'])
@login_required()
def order_detail(order_id):
    order, error = _get_order_or_404(order_id)
    if error:
        return error
    if not _can_view(order):
        return err('无权查看该工单', 403)

    data = order.to_dict(with_relations=True)
    data['images'] = [i.to_dict() for i in
                      OrderImage.query.filter_by(order_id=order.id).order_by(OrderImage.id).all()]
    data['progress'] = [p.to_dict() for p in
                        OrderProgress.query.filter_by(order_id=order.id)
                        .order_by(OrderProgress.created_at.desc(), OrderProgress.id.desc()).all()]
    rating = Rating.query.filter_by(order_id=order.id).first()
    data['rating'] = rating.to_dict() if rating else None
    return ok(data)


@orders_bp.route('/<int:order_id>/assign', methods=['PUT'])
@login_required(roles=['admin'])
def assign_order(order_id):
    order, error = _get_order_or_404(order_id)
    if error:
        return error
    if order.status != 'submitted':
        return err('仅待派单状态的工单可以派单')

    data = request.get_json(silent=True) or {}
    worker_id = data.get('worker_id')
    worker = User.query.get(worker_id) if worker_id else None
    if worker is None or worker.role != 'worker' or worker.status != 1:
        return err('维修人员不存在或不可用')

    order.worker_id = worker.id
    order.status = 'assigned'
    order.assigned_at = datetime.now()
    db.session.add(OrderProgress(order_id=order.id, status='assigned',
                                 operator_id=g.current_user.id,
                                 remark='管理员将工单派发给维修人员「%s」' % worker.name))
    db.session.commit()
    return ok(order.to_dict(with_relations=True), '派单成功')


@orders_bp.route('/<int:order_id>/reassign', methods=['PUT'])
@login_required(roles=['admin'])
def reassign_order(order_id):
    order, error = _get_order_or_404(order_id)
    if error:
        return error
    if order.status not in ('assigned', 'repairing'):
        return err('当前状态不支持转派')

    data = request.get_json(silent=True) or {}
    worker_id = data.get('worker_id')
    worker = User.query.get(worker_id) if worker_id else None
    if worker is None or worker.role != 'worker' or worker.status != 1:
        return err('维修人员不存在或不可用')

    order.worker_id = worker.id
    order.status = 'assigned'
    db.session.add(OrderProgress(order_id=order.id, status='assigned',
                                 operator_id=g.current_user.id,
                                 remark='管理员将工单转派给维修人员「%s」' % worker.name))
    db.session.commit()
    return ok(order.to_dict(with_relations=True), '转派成功')


@orders_bp.route('/<int:order_id>/grab', methods=['PUT'])
@login_required(roles=['worker'])
def grab_order(order_id):
    """工单池抢单：维修人员主动认领，抢单即接单，直接进入维修中"""
    order, error = _get_order_or_404(order_id)
    if error:
        return error
    if order.status != 'submitted':
        return err('手慢了，该工单已被派发或抢走')
    if order.worker_id == g.current_user.id:
        return err('该工单已由您负责')

    data = request.get_json(silent=True) or {}
    scheduled_date = (data.get('scheduled_date') or '').strip()
    if scheduled_date:
        try:
            order.scheduled_date = datetime.strptime(scheduled_date, '%Y-%m-%d')
        except ValueError:
            return err('上门日期格式不正确')

    order.worker_id = g.current_user.id
    order.status = 'repairing'
    order.assigned_at = datetime.now()
    order.dispatch_type = 'grab'
    remark = '维修人员「%s」主动抢单，直接进入维修' % g.current_user.name
    if order.scheduled_date:
        remark += '，计划上门日期：%s' % order.scheduled_date.strftime('%Y-%m-%d')
    db.session.add(OrderProgress(order_id=order.id, status='repairing',
                                 operator_id=g.current_user.id, remark=remark))
    db.session.commit()
    return ok(order.to_dict(with_relations=True), '抢单成功，工单已进入维修中')


@orders_bp.route('/<int:order_id>/accept', methods=['PUT'])
@login_required(roles=['worker'])
def accept_order(order_id):
    order, error = _get_order_or_404(order_id)
    if error:
        return error
    if order.worker_id != g.current_user.id:
        return err('该工单未派发给当前维修人员', 403)
    if order.status != 'assigned':
        return err('仅待接单状态的工单可以接单')

    order.status = 'repairing'
    data = request.get_json(silent=True) or {}
    scheduled_date = (data.get('scheduled_date') or '').strip()
    if scheduled_date:
        try:
            order.scheduled_date = datetime.strptime(scheduled_date, '%Y-%m-%d')
        except ValueError:
            return err('上门日期格式不正确')
    remark = (data.get('remark') or '').strip()
    remark_text = '维修人员已接单。' + remark
    if order.scheduled_date:
        remark_text += '计划上门日期：%s' % order.scheduled_date.strftime('%Y-%m-%d')
    db.session.add(OrderProgress(order_id=order.id, status='repairing',
                                 operator_id=g.current_user.id, remark=remark_text))
    db.session.commit()
    return ok(order.to_dict(with_relations=True), '接单成功')


@orders_bp.route('/<int:order_id>/reject', methods=['PUT'])
@login_required(roles=['worker'])
def reject_order(order_id):
    order, error = _get_order_or_404(order_id)
    if error:
        return error
    if order.worker_id != g.current_user.id:
        return err('该工单未派发给当前维修人员', 403)
    if order.status != 'assigned':
        return err('仅待接单状态的工单可以拒单')

    reason = ((request.get_json(silent=True) or {}).get('reason') or '').strip()
    if not reason:
        return err('请填写拒单原因')
    order.worker_id = None
    order.status = 'submitted'
    order.assigned_at = None
    db.session.add(OrderProgress(order_id=order.id, status='rejected',
                                 operator_id=g.current_user.id,
                                 remark='维修人员拒单，原因：%s。工单退回工单池' % reason))
    db.session.commit()
    return ok(order.to_dict(with_relations=True), '已拒单，工单退回工单池')


@orders_bp.route('/<int:order_id>/progress', methods=['PUT'])
@login_required(roles=['worker'])
def update_progress(order_id):
    order, error = _get_order_or_404(order_id)
    if error:
        return error
    if order.worker_id != g.current_user.id:
        return err('该工单未派发给当前维修人员', 403)
    if order.status != 'repairing':
        return err('仅维修中状态可更新进度')

    remark = ((request.get_json(silent=True) or {}).get('remark') or '').strip()
    if not remark:
        return err('请填写进度说明')
    db.session.add(OrderProgress(order_id=order.id, status='repairing',
                                 operator_id=g.current_user.id, remark=remark))
    db.session.commit()
    return ok(order.to_dict(with_relations=True), '进度已更新')


@orders_bp.route('/<int:order_id>/complete', methods=['PUT'])
@login_required(roles=['worker'])
def complete_order(order_id):
    order, error = _get_order_or_404(order_id)
    if error:
        return error
    if order.worker_id != g.current_user.id:
        return err('该工单未派发给当前维修人员', 403)
    if order.status != 'repairing':
        return err('仅维修中状态可标记完成')

    data = request.get_json(silent=True) or {}
    result = (data.get('result') or '').strip()
    if not result:
        return err('请填写维修结果')
    materials = (data.get('materials') or '').strip()
    cost = data.get('cost')

    order.status = 'completed'
    order.completed_at = datetime.now()
    order.materials = materials or None
    if cost is not None and str(cost).strip() != '':
        try:
            cost_value = float(cost)
        except (TypeError, ValueError):
            return err('材料费用格式不正确')
        if cost_value < 0:
            return err('材料费用不能为负数')
        order.cost = cost_value
    remark = '维修完成。结果：%s' % result
    if materials:
        remark += '；使用材料：%s' % materials
    if order.cost is not None:
        remark += '；材料费用：%.2f 元（学生端可见）' % float(order.cost)
    db.session.add(OrderProgress(order_id=order.id, status='completed',
                                 operator_id=g.current_user.id, remark=remark))
    db.session.commit()
    return ok(order.to_dict(with_relations=True), '已标记维修完成')


@orders_bp.route('/<int:order_id>/rate', methods=['POST'])
@login_required(roles=['student'])
def rate_order(order_id):
    order, error = _get_order_or_404(order_id)
    if error:
        return error
    if order.student_id != g.current_user.id:
        return err('仅报修学生本人可评价', 403)
    if order.status != 'completed':
        return err('维修完成后才能评价')

    data = request.get_json(silent=True) or {}
    try:
        speed = int(data.get('speed_score'))
        quality = int(data.get('quality_score'))
    except (TypeError, ValueError):
        return err('评分格式不正确')
    if not (1 <= speed <= 5 and 1 <= quality <= 5):
        return err('评分范围为1-5星')

    rating = Rating(order_id=order.id, student_id=g.current_user.id,
                    worker_id=order.worker_id, speed_score=speed,
                    quality_score=quality, comment=(data.get('comment') or '').strip() or None)
    order.status = 'rated'
    db.session.add(rating)
    db.session.add(OrderProgress(order_id=order.id, status='rated',
                                 operator_id=g.current_user.id, remark='学生完成评价'))
    db.session.commit()
    return ok(rating.to_dict(), '评价提交成功')


@orders_bp.route('/<int:order_id>/images', methods=['POST'])
@login_required()
def upload_images(order_id):
    order, error = _get_order_or_404(order_id)
    if error:
        return error
    user = g.current_user
    image_type = request.form.get('type', 'report')
    if image_type == 'report':
        if order.student_id != user.id or order.status not in ('submitted', 'assigned', 'repairing'):
            return err('仅报修学生本人可在维修完成前上传报修图片', 403)
    elif image_type == 'repair':
        if order.worker_id != user.id or order.status not in ('repairing', 'completed'):
            return err('仅负责维修人员可上传维修后图片', 403)
    else:
        return err('图片类型不合法')

    existing = OrderImage.query.filter_by(order_id=order.id, type=image_type).count()
    files = request.files.getlist('files')
    if not files:
        return err('请选择要上传的图片')
    if existing + len(files) > 3:
        return err('每种类型最多上传3张图片')

    saved = []
    for item in files:
        filename = save_image(item)
        if filename is None:
            return err('存在不支持的图片格式（仅支持 png/jpg/jpeg/gif/webp）')
        image = OrderImage(order_id=order.id, image_path=filename, type=image_type)
        db.session.add(image)
        saved.append(image)
    db.session.commit()
    return ok([i.to_dict() for i in saved], '上传成功')


@orders_bp.route('/schedule', methods=['GET'])
@login_required(roles=['worker'])
def worker_schedule():
    """维修人员日程：返回所有已设定上门日期的工单，供日/周/月日历展示"""
    month = request.args.get('month') or None
    query = RepairOrder.query.filter(
        RepairOrder.worker_id == g.current_user.id,
        RepairOrder.scheduled_date.isnot(None),
        RepairOrder.status.in_(['assigned', 'repairing']))
    if month:
        try:
            start = datetime.strptime(month, '%Y-%m')
            end = (start.replace(day=28) + timedelta(days=4)).replace(day=1)
            query = query.filter(RepairOrder.scheduled_date >= start,
                                 RepairOrder.scheduled_date < end)
        except ValueError:
            return err('月份格式不正确')
    orders = query.order_by(RepairOrder.scheduled_date).all()
    return ok([o.to_dict(with_relations=True) for o in orders])


@orders_bp.route('/worker/stats', methods=['GET'])
@login_required(roles=['worker'])
def worker_stats():
    user = g.current_user
    now = datetime.now()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    base = RepairOrder.query.filter_by(worker_id=user.id)
    total = base.count()
    completed = base.filter(RepairOrder.status.in_(['completed', 'rated'])).count()
    # 本月接单按学生报修日(created_at)归属：哪天预约就算哪天接的单
    month_total = base.filter(RepairOrder.created_at >= month_start).count()
    month_completed = base.filter(RepairOrder.completed_at >= month_start).count()

    ratings = Rating.query.filter_by(worker_id=user.id).all()
    avg_score = round(sum((r.speed_score + r.quality_score) / 2 for r in ratings) / len(ratings), 1) if ratings else None
    return ok({
        'total_orders': total,
        'total_completed': completed,
        'month_orders': month_total,
        'month_completed': month_completed,
        'completion_rate': round(month_completed / month_total * 100, 1) if month_total else 0,
        'avg_score': avg_score,
    })


@orders_bp.route('/student/stats', methods=['GET'])
@login_required(roles=['student'])
def student_stats():
    from app.utils.auto_dispatch import get_followup_days
    user = g.current_user
    base = RepairOrder.query.filter_by(student_id=user.id)
    total = base.count()
    processing = base.filter(RepairOrder.status.in_(['submitted', 'assigned', 'repairing'])).count()
    completed = base.filter(RepairOrder.status.in_(['completed', 'rated'])).count()
    # 满意度自动回访：完成超过 N 天仍未评价的工单数
    followup_deadline = datetime.now() - timedelta(days=get_followup_days())
    unrated = base.filter(RepairOrder.status == 'completed',
                          RepairOrder.completed_at < followup_deadline).count()
    return ok({'total': total, 'processing': processing, 'completed': completed,
               'unrated': unrated})
