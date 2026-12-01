import io
from datetime import datetime, timedelta

from flask import Blueprint, g, request, send_file
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from sqlalchemy import or_

from app import db
from app.models import Rating, RepairOrder, SystemConfig, User
from app.utils.auto_dispatch import (get_config, is_order_timeout, pick_worker_for_order,
                                     try_auto_assign)
from app.utils.auth_helper import login_required
from app.utils.response import err, ok, page

admin_bp = Blueprint('admin', __name__)

STATUS_CN = {'submitted': '待派单', 'assigned': '待接单', 'repairing': '维修中',
             'completed': '已完成', 'rated': '已评价'}
CATEGORY_CN = {'water': '水电维修', 'electric': '水电维修', 'furniture': '家具损坏',
               'door': '门窗问题', 'network': '网络故障', 'other': '其他'}


@admin_bp.route('/users', methods=['GET'])
@login_required(roles=['admin'])
def list_users():
    role = request.args.get('role') or None
    keyword = (request.args.get('keyword') or '').strip()
    page_no = max(int(request.args.get('page', 1) or 1), 1)
    page_size = min(int(request.args.get('page_size', 10) or 10), 50)

    query = User.query
    if role:
        query = query.filter_by(role=role)
    if keyword:
        like = '%%%s%%' % keyword
        query = query.filter(or_(User.username.like(like), User.name.like(like),
                                  User.phone.like(like)))
    total = query.count()
    users = query.order_by(User.id).offset((page_no - 1) * page_size).limit(page_size).all()
    return ok(page([u.to_dict() for u in users], total, page_no, page_size))


@admin_bp.route('/users/<int:user_id>/status', methods=['PUT'])
@login_required(roles=['admin'])
def toggle_user_status(user_id):
    user = User.query.get(user_id)
    if user is None:
        return err('用户不存在')
    if user.id == g.current_user.id:
        return err('不能禁用自己的账号')
    data = request.get_json(silent=True) or {}
    status = data.get('status')
    if status not in (0, 1):
        return err('状态值不合法')
    user.status = status
    db.session.commit()
    return ok(user.to_dict(), '已启用' if status == 1 else '已禁用')


@admin_bp.route('/users/<int:user_id>', methods=['PUT'])
@login_required(roles=['admin'])
def update_user(user_id):
    user = User.query.get(user_id)
    if user is None:
        return err('用户不存在')
    data = request.get_json(silent=True) or {}
    if (data.get('name') or '').strip():
        user.name = data.get('name').strip()
    user.phone = (data.get('phone') or '').strip() or None
    if user.role == 'worker':
        user.specialty = (data.get('specialty') or '').strip() or None
        user.area = (data.get('area') or '').strip() or None
    db.session.commit()
    return ok(user.to_dict(), '更新成功')


@admin_bp.route('/workers', methods=['GET'])
@login_required(roles=['admin'])
def list_workers():
    """维修人员列表（含在手工单量、本月完成数、平均评分），用于派单与维修人员管理"""
    now = datetime.now()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    workers = User.query.filter_by(role='worker').order_by(User.id).all()
    result = []
    for w in workers:
        base = RepairOrder.query.filter_by(worker_id=w.id)
        active = base.filter(RepairOrder.status.in_(['assigned', 'repairing'])).count()
        month_done = base.filter(RepairOrder.completed_at >= month_start).count()
        ratings = Rating.query.filter_by(worker_id=w.id).all()
        avg = round(sum((r.speed_score + r.quality_score) / 2 for r in ratings) / len(ratings), 1) \
            if ratings else None
        item = w.to_dict()
        item['active_orders'] = active
        item['month_completed'] = month_done
        item['avg_score'] = avg
        result.append(item)
    return ok(result)


@admin_bp.route('/config', methods=['GET'])
@login_required(roles=['admin'])
def get_system_config():
    return ok({
        'auto_dispatch_enabled': get_config('auto_dispatch_enabled') == '1',
        'timeout_hours': int(get_config('timeout_hours')),
        'followup_days': int(get_config('followup_days')),
    })


@admin_bp.route('/config', methods=['PUT'])
@login_required(roles=['admin'])
def update_system_config():
    data = request.get_json(silent=True) or {}
    updates = []
    if 'auto_dispatch_enabled' in data:
        value = '1' if data.get('auto_dispatch_enabled') else '0'
        updates.append(('auto_dispatch_enabled', value))
    for key in ('timeout_hours', 'followup_days'):
        if key in data:
            try:
                value = str(int(data.get(key)))
            except (TypeError, ValueError):
                return err('%s 必须为整数' % key)
            if int(value) <= 0:
                return err('%s 必须大于0' % key)
            updates.append((key, value))
    for key, value in updates:
        item = SystemConfig.query.filter_by(config_key=key).first()
        if item:
            item.config_value = value
        else:
            db.session.add(SystemConfig(config_key=key, config_value=value))
    db.session.commit()
    return ok(None, '配置已更新')


@admin_bp.route('/auto-dispatch', methods=['POST'])
@login_required(roles=['admin'])
def batch_auto_dispatch():
    """一键自动派单：对工单池中全部待派工单执行自动匹配派发"""
    pool = RepairOrder.query.filter_by(status='submitted').all()
    success, skipped = 0, 0
    for order in pool:
        if try_auto_assign(order):
            success += 1
        else:
            skipped += 1
    db.session.commit()
    return ok({'success': success, 'skipped': skipped},
              '自动派单完成：成功派发 %d 单，%d 单无匹配人员留在工单池' % (success, skipped))


@admin_bp.route('/overview', methods=['GET'])
@login_required(roles=['admin'])
def overview():
    now = datetime.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    today_orders = RepairOrder.query.filter(RepairOrder.created_at >= today_start).count()
    pending_assign = RepairOrder.query.filter_by(status='submitted').count()
    processing = RepairOrder.query.filter(RepairOrder.status.in_(['assigned', 'repairing'])).count()
    completed = RepairOrder.query.filter(RepairOrder.status.in_(['completed', 'rated'])).count()
    ratings = Rating.query.all()
    avg_rating = round(sum((r.speed_score + r.quality_score) / 2 for r in ratings) / len(ratings), 1) \
        if ratings else None
    recent = RepairOrder.query.order_by(RepairOrder.created_at.desc()).limit(5).all()

    # 超时预警：待派单/待接单超阈值的工单
    from app.utils.auto_dispatch import get_followup_days
    timeout_orders = [o for o in RepairOrder.query.filter(
        RepairOrder.status.in_(['submitted', 'assigned'])).all() if is_order_timeout(o)]
    # 满意度自动回访：完成超 N 天未评价
    followup_deadline = now - timedelta(days=get_followup_days())
    unrated = RepairOrder.query.filter(RepairOrder.status == 'completed',
                                       RepairOrder.completed_at < followup_deadline).count()
    # 本月材料费用
    month_cost = db.session.query(db.func.coalesce(db.func.sum(RepairOrder.cost), 0)) \
        .filter(RepairOrder.completed_at >= month_start).scalar()

    return ok({
        'today_orders': today_orders,
        'pending_assign': pending_assign,
        'processing': processing,
        'completed': completed,
        'avg_rating': avg_rating,
        'recent_orders': [o.to_dict(with_relations=True) for o in recent],
        'timeout_count': len(timeout_orders),
        'timeout_orders': [o.to_dict(with_relations=True) for o in timeout_orders[:5]],
        'unrated_count': unrated,
        'month_cost': float(month_cost),
    })


@admin_bp.route('/statistics/category', methods=['GET'])
@login_required(roles=['admin'])
def stats_category():
    rows = db.session.query(RepairOrder.category, db.func.count(RepairOrder.id)) \
        .group_by(RepairOrder.category).all()
    merged = {}
    for c, n in rows:
        name = CATEGORY_CN.get(c, c)
        merged[name] = merged.get(name, 0) + n
    return ok([{'name': k, 'value': v} for k, v in merged.items()])


@admin_bp.route('/statistics/daily', methods=['GET'])
@login_required(roles=['admin'])
def stats_daily():
    days = int(request.args.get('days', 14) or 14)
    start = (datetime.now() - timedelta(days=days - 1)).replace(hour=0, minute=0, second=0, microsecond=0)
    rows = db.session.query(db.func.date(RepairOrder.created_at), db.func.count(RepairOrder.id)) \
        .filter(RepairOrder.created_at >= start).group_by(db.func.date(RepairOrder.created_at)).all()
    count_map = {str(d): n for d, n in rows}
    result = []
    for i in range(days):
        day = (start + timedelta(days=i)).strftime('%Y-%m-%d')
        result.append({'date': day[5:], 'count': count_map.get(day, 0)})
    return ok(result)


@admin_bp.route('/statistics/building', methods=['GET'])
@login_required(roles=['admin'])
def stats_building():
    rows = db.session.query(RepairOrder.building, db.func.count(RepairOrder.id)) \
        .group_by(RepairOrder.building) \
        .order_by(db.func.count(RepairOrder.id).desc()).limit(10).all()
    return ok([{'building': b, 'count': n} for b, n in rows])


def _efficiency_data():
    workers = User.query.filter_by(role='worker').all()
    result = []
    for w in workers:
        base = RepairOrder.query.filter_by(worker_id=w.id)
        total = base.count()
        done = base.filter(RepairOrder.status.in_(['completed', 'rated'])).count()
        ratings = Rating.query.filter_by(worker_id=w.id).all()
        avg = round(sum((r.speed_score + r.quality_score) / 2 for r in ratings) / len(ratings), 1) \
            if ratings else None

        assigned_orders = base.filter(RepairOrder.assigned_at.isnot(None)).all()
        response_hours = []
        for o in assigned_orders:
            delta = o.assigned_at - o.created_at
            response_hours.append(delta.total_seconds() / 3600)
        done_orders = base.filter(RepairOrder.completed_at.isnot(None)).all()
        repair_hours = [(o.completed_at - o.created_at).total_seconds() / 3600 for o in done_orders]

        result.append({
            'id': w.id,
            'name': w.name,
            'specialty': w.specialty,
            'total_orders': total,
            'completed': done,
            'completion_rate': round(done / total * 100, 1) if total else 0,
            'avg_score': avg,
            'avg_response_hours': round(sum(response_hours) / len(response_hours), 1) if response_hours else None,
            'avg_repair_hours': round(sum(repair_hours) / len(repair_hours), 1) if repair_hours else None,
        })
    result.sort(key=lambda x: (x['avg_score'] is None, -(x['avg_score'] or 0)))
    return result


@admin_bp.route('/statistics/efficiency', methods=['GET'])
@login_required(roles=['admin'])
def stats_efficiency():
    return ok(_efficiency_data())


@admin_bp.route('/statistics/export', methods=['GET'])
@login_required(roles=['admin'])
def export_excel():
    orders = RepairOrder.query.order_by(RepairOrder.created_at.desc()).all()
    efficiency = _efficiency_data()

    wb = Workbook()
    header_fill = PatternFill('solid', fgColor='2F6BFF')
    header_font = Font(color='FFFFFF', bold=True)
    center = Alignment(horizontal='center', vertical='center')

    ws = wb.active
    ws.title = '工单明细'
    headers = ['工单编号', '报修学生', '维修人员', '报修类型', '楼栋', '房间',
               '故障描述', '预约时段', '状态', '提交时间', '派单时间', '完成时间']
    ws.append(headers)
    for idx, name in enumerate(headers, 1):
        cell = ws.cell(row=1, column=idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = center
    for o in orders:
        ws.append([o.order_no, o.student.name if o.student else '',
                   o.worker.name if o.worker else '', CATEGORY_CN.get(o.category, o.category),
                   o.building, o.room, o.description, o.appointment or '',
                   STATUS_CN.get(o.status, o.status),
                   o.created_at, o.assigned_at, o.completed_at])
    for col in 'ABCDEFGHIJKL':
        ws.column_dimensions[col].width = 18
    ws.column_dimensions['G'].width = 40

    ws2 = wb.create_sheet('维修效率')
    headers2 = ['维修人员', '工种', '总接单数', '完成数', '完成率(%)', '平均评分',
                '平均响应(小时)', '平均完成(小时)']
    ws2.append(headers2)
    for idx, name in enumerate(headers2, 1):
        cell = ws2.cell(row=1, column=idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = center
    for e in efficiency:
        ws2.append([e['name'], e['specialty'] or '', e['total_orders'], e['completed'],
                    e['completion_rate'], e['avg_score'] if e['avg_score'] is not None else '暂无',
                    e['avg_response_hours'] if e['avg_response_hours'] is not None else '暂无',
                    e['avg_repair_hours'] if e['avg_repair_hours'] is not None else '暂无'])
    for col in 'ABCDEFGH':
        ws2.column_dimensions[col].width = 16

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    filename = '宿舍报修统计报表_%s.xlsx' % datetime.now().strftime('%Y%m%d')
    return send_file(buf, as_attachment=True, download_name=filename,
                     mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
