import time

from app.models.repair_order import RepairOrder


def generate_order_no():
    """生成工单编号：WX + 日期 + 3位流水，如 WX20261129001"""
    today = time.strftime('%Y%m%d')
    prefix = 'WX' + today
    last = RepairOrder.query.filter(RepairOrder.order_no.like(prefix + '%')) \
        .order_by(RepairOrder.order_no.desc()).first()
    seq = int(last.order_no[-3:]) + 1 if last else 1
    return '%s%03d' % (prefix, seq)
