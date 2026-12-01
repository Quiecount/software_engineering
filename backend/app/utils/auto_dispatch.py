"""自动派单引擎：按报修类型匹配工种 + 楼栋区域就近 + 在手单量均衡"""
import re
from datetime import datetime, timedelta

from app import db
from app.models import RepairOrder, SystemConfig, User

CATEGORY_SPECIALTY = {
    'water': '水电维修',
    'electric': '水电维修',
    'furniture': '家具维修',
    'door': '门窗维修',
    'network': '网络维护',
    'other': '综合维修',
}

CONFIG_DEFAULTS = {
    'auto_dispatch_enabled': '1',
    'timeout_hours': '48',
    'followup_days': '3',
}


def get_config(key):
    item = SystemConfig.query.filter_by(config_key=key).first()
    return item.config_value if item else CONFIG_DEFAULTS.get(key)


def is_auto_dispatch_enabled():
    return get_config('auto_dispatch_enabled') == '1'


def get_timeout_hours():
    try:
        return int(get_config('timeout_hours'))
    except (TypeError, ValueError):
        return 48


def get_followup_days():
    try:
        return int(get_config('followup_days'))
    except (TypeError, ValueError):
        return 3


def building_in_area(building, area):
    """判断楼栋是否落在维修人员负责区域内。area 形如 '1-4栋' 或 '全校'"""
    if not area:
        return False
    if '全校' in area:
        return True
    num_match = re.search(r'\d+', str(building) or '')
    if not num_match:
        return False
    num = int(num_match.group())
    for lo, hi in re.findall(r'(\d+)\s*[-–]\s*(\d+)', area):
        if int(lo) <= num <= int(hi):
            return True
    for single in re.findall(r'(?<![\d-])(\d+)\s*栋', area):
        if int(single) == num:
            return True
    return False


def is_order_timeout(order, now=None):
    """超时预警：待派单超阈值未派 / 已派单超阈值未接"""
    now = now or datetime.now()
    hours = get_timeout_hours()
    if order.status == 'submitted':
        return now - order.created_at > timedelta(hours=hours)
    if order.status == 'assigned' and order.assigned_at:
        return now - order.assigned_at > timedelta(hours=hours)
    return False


def pick_worker_for_order(order):
    """为工单挑选维修人员：先匹配工种，再按「区域就近优先 + 在手单量最少」排序"""
    specialty = CATEGORY_SPECIALTY.get(order.category)
    if not specialty:
        return None
    workers = User.query.filter_by(role='worker', status=1, specialty=specialty).all()
    if not workers:
        return None

    def sort_key(w):
        active = RepairOrder.query.filter(
            RepairOrder.worker_id == w.id,
            RepairOrder.status.in_(['assigned', 'repairing'])).count()
        area_match = 0 if building_in_area(order.building, w.area) else 1
        return (area_match, active, w.id)

    workers.sort(key=sort_key)
    return workers[0]


def assign_order_to(order, worker, dispatch_type, operator, remark):
    """统一派单落库：更新工单 + 写进度记录"""
    order.worker_id = worker.id
    order.status = 'assigned'
    order.assigned_at = datetime.now()
    order.dispatch_type = dispatch_type
    from app.models import OrderProgress
    db.session.add(OrderProgress(order_id=order.id, status='assigned',
                                 operator_id=operator.id if operator else worker.id,
                                 remark=remark))


def try_auto_assign(order, operator=None):
    """尝试自动派单。成功返回 True（已提交事务由调用方控制），无匹配返回 False"""
    if not is_auto_dispatch_enabled():
        return False
    if order.status != 'submitted':
        return False
    worker = pick_worker_for_order(order)
    if worker is None:
        return False
    area_note = '（区域就近）' if building_in_area(order.building, worker.area) else ''
    assign_order_to(order, worker, 'auto', operator,
                    '系统自动派单：按「%s」类型匹配工种「%s」，派发给维修人员「%s」%s'
                    % (order.category, worker.specialty, worker.name, area_note))
    return True
