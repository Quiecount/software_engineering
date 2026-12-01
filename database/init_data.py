"""数据库测试数据初始化脚本：python database/init_data.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'backend'))

from datetime import datetime, timedelta

import bcrypt
from app import create_app, db
from app.models import Announcement, Knowledge, OrderProgress, Rating, RepairOrder, SystemConfig, User


def hash_pw(raw):
    return bcrypt.hashpw(raw.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def main():
    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()
        now = datetime.now()

        admin = User(username='admin', password=hash_pw('admin123'), role='admin',
                     name='系统管理员', phone='13800000001',
                     created_at=datetime(2023, 9, 1, 9, 0, 0))
        db.session.add(admin)

        workers = [
            User(username='worker01', password=hash_pw('123456'), role='worker', name='王师傅',
                 phone='13900000001', specialty='水电维修', area='1-4栋',
                 created_at=datetime(2023, 9, 5, 10, 30, 0)),
            User(username='worker02', password=hash_pw('123456'), role='worker', name='李师傅',
                 phone='13900000002', specialty='家具维修', area='5-8栋',
                 created_at=datetime(2023, 10, 16, 14, 20, 0)),
            User(username='worker03', password=hash_pw('123456'), role='worker', name='张师傅',
                 phone='13900000003', specialty='网络维护', area='全校',
                 created_at=datetime(2024, 3, 2, 11, 0, 0)),
            User(username='worker04', password=hash_pw('123456'), role='worker', name='赵师傅',
                 phone='13900000004', specialty='门窗维修', area='全校',
                 created_at=datetime(2024, 6, 18, 15, 45, 0)),
            User(username='worker05', password=hash_pw('123456'), role='worker', name='陈师傅',
                 phone='13900000005', specialty='水电维修', area='5-8栋',
                 created_at=datetime(2024, 8, 20, 9, 30, 0)),
            User(username='worker06', password=hash_pw('123456'), role='worker', name='周师傅',
                 phone='13900000006', specialty='家具维修', area='1-4栋',
                 created_at=datetime(2025, 1, 10, 13, 50, 0)),
            User(username='worker07', password=hash_pw('123456'), role='worker', name='吴师傅',
                 phone='13900000007', specialty='网络维护', area='全校',
                 created_at=datetime(2025, 3, 5, 10, 15, 0)),
            User(username='worker08', password=hash_pw('123456'), role='worker', name='郑师傅',
                 phone='13900000008', specialty='综合维修', area='全校',
                 created_at=datetime(2025, 9, 1, 8, 55, 0)),
        ]
        db.session.add_all(workers)

        students = [
            User(username='2405001', password=hash_pw('123456'), role='student', name='唐瑀含',
                 phone='13700000001', building='3栋', room='302',
                 created_at=datetime(2024, 9, 1, 8, 40, 0)),
            User(username='2405002', password=hash_pw('123456'), role='student', name='蓝莹',
                 phone='13700000002', building='3栋', room='303',
                 created_at=datetime(2024, 9, 1, 9, 15, 0)),
            User(username='2405003', password=hash_pw('123456'), role='student', name='马奕颖',
                 phone='13700000003', building='6栋', room='515',
                 created_at=datetime(2024, 9, 2, 10, 5, 0)),
            User(username='2405004', password=hash_pw('123456'), role='student', name='林晓峰',
                 phone='13700000004', building='1栋', room='101',
                 created_at=datetime(2024, 9, 2, 10, 30, 0)),
            User(username='2405005', password=hash_pw('123456'), role='student', name='张子涵',
                 phone='13700000005', building='2栋', room='205',
                 created_at=datetime(2024, 9, 3, 8, 50, 0)),
            User(username='2405006', password=hash_pw('123456'), role='student', name='刘一诺',
                 phone='13700000006', building='4栋', room='418',
                 created_at=datetime(2024, 9, 3, 9, 5, 0)),
            User(username='2405007', password=hash_pw('123456'), role='student', name='黄嘉怡',
                 phone='13700000007', building='5栋', room='512',
                 created_at=datetime(2024, 9, 4, 14, 20, 0)),
            User(username='2405008', password=hash_pw('123456'), role='student', name='徐浩然',
                 phone='13700000008', building='6栋', room='620',
                 created_at=datetime(2024, 9, 4, 14, 45, 0)),
            User(username='2405009', password=hash_pw('123456'), role='student', name='高雨欣',
                 phone='13700000009', building='7栋', room='311',
                 created_at=datetime(2024, 9, 5, 11, 10, 0)),
            User(username='2405010', password=hash_pw('123456'), role='student', name='罗天成',
                 phone='13700000010', building='8栋', room='108',
                 created_at=datetime(2024, 9, 5, 11, 25, 0)),
        ]
        db.session.add_all(students)
        db.session.flush()

        def make_no(dt, seq=1):
            return 'WX%s%03d' % (dt.strftime('%Y%m%d'), seq)

        d = {n: now - timedelta(days=n) for n in range(10)}

        orders = [
            # —— 已评价 ——
            RepairOrder(order_no=make_no(d[9]), student_id=students[0].id, worker_id=workers[0].id,
                        category='water', building='3栋', room='302',
                        description='洗手间水龙头漏水，关不紧，一直滴水。',
                        appointment='工作日 14:00-17:00', status='rated', dispatch_type='auto',
                        materials='阀芯x1', cost=12.50,
                        created_at=d[9], assigned_at=d[9] + timedelta(hours=2), completed_at=d[8]),
            RepairOrder(order_no=make_no(d[7]), student_id=students[3].id, worker_id=workers[4].id,
                        category='electric', building='1栋', room='101',
                        description='书桌旁的插座松动，插上充电器接触不良。',
                        appointment='工作日 18:00-20:00', status='rated', dispatch_type='auto',
                        materials='插座面板x1', cost=15.00,
                        created_at=d[7], assigned_at=d[6], completed_at=d[5]),
            # —— 已完成（待评价）——
            RepairOrder(order_no=make_no(d[8]), student_id=students[1].id, worker_id=workers[1].id,
                        category='furniture', building='3栋', room='303',
                        description='宿舍衣柜门铰链脱落，柜门无法关闭。',
                        appointment='工作日 09:00-12:00', status='completed', dispatch_type='manual',
                        materials='铰链x2、螺丝若干', cost=25.00,
                        created_at=d[8], assigned_at=d[7], completed_at=d[6]),
            RepairOrder(order_no=make_no(d[5]), student_id=students[8].id, worker_id=workers[3].id,
                        category='door', building='7栋', room='311',
                        description='宿舍窗户锁扣损坏，窗户关不严，晚上有风声很响。',
                        appointment='周末 14:00-17:00', status='completed', dispatch_type='grab',
                        materials='锁扣x1', cost=8.00,
                        created_at=d[5], assigned_at=d[5] + timedelta(hours=2), completed_at=d[3]),
            RepairOrder(order_no=make_no(now - timedelta(hours=6), 2), student_id=students[7].id,
                        worker_id=workers[0].id,
                        category='water', building='6栋', room='620',
                        description='洗手池下方进水软管渗水，地面一直有积水。',
                        appointment='随时', status='completed', dispatch_type='manual',
                        materials='软管x1', cost=18.00,
                        created_at=now - timedelta(hours=6), assigned_at=now - timedelta(hours=5),
                        completed_at=now - timedelta(hours=2)),
            # —— 维修中 ——
            RepairOrder(order_no=make_no(d[4]), student_id=students[2].id, worker_id=workers[2].id,
                        category='network', building='6栋', room='515',
                        description='宿舍网口无法连接网络，网线插上无反应。',
                        appointment='周末 10:00-12:00', status='repairing', dispatch_type='auto',
                        scheduled_date=now.date() + timedelta(days=1),
                        created_at=d[4], assigned_at=d[3]),
            RepairOrder(order_no=make_no(now - timedelta(hours=4), 3), student_id=students[5].id,
                        worker_id=workers[4].id,
                        category='electric', building='4栋', room='418',
                        description='宿舍顶灯闪烁后熄灭，换了灯管还是不亮。',
                        appointment='工作日 18:00-20:00', status='repairing', dispatch_type='auto',
                        scheduled_date=now.date() + timedelta(days=1),
                        created_at=now - timedelta(hours=4), assigned_at=now - timedelta(hours=3)),
            RepairOrder(order_no=make_no(d[2]), student_id=students[6].id, worker_id=workers[6].id,
                        category='network', building='5栋', room='512',
                        description='宿舍 WiFi 信号极差，视频会议频繁掉线。',
                        appointment='工作日 20:00-22:00', status='repairing', dispatch_type='grab',
                        scheduled_date=now.date(),
                        created_at=d[2], assigned_at=d[2] + timedelta(hours=1)),
            # —— 待接单 ——
            RepairOrder(order_no=make_no(now - timedelta(hours=3), 4), student_id=students[4].id,
                        worker_id=workers[5].id,
                        category='furniture', building='2栋', room='205',
                        description='上铺床梯第三级踏板断裂，上下床不安全。',
                        appointment='工作日 14:00-17:00', status='assigned', dispatch_type='manual',
                        created_at=now - timedelta(hours=3), assigned_at=now - timedelta(hours=1)),
            RepairOrder(order_no=make_no(d[1]), student_id=students[9].id, worker_id=workers[7].id,
                        category='other', building='8栋', room='108',
                        description='宿舍门牌掉落，猫眼松动，希望帮忙固定。',
                        appointment='周末 09:00-11:00', status='assigned', dispatch_type='manual',
                        created_at=d[1], assigned_at=now - timedelta(hours=4)),
            # —— 待派单（工单池）——
            RepairOrder(order_no=make_no(d[3]), student_id=students[0].id, category='door',
                        building='3栋', room='302',
                        description='宿舍阳台推拉门滑轮脱轨，推不动也关不上。',
                        appointment='工作日 14:00-17:00', status='submitted',
                        created_at=d[3]),
            RepairOrder(order_no=make_no(d[2], 2), student_id=students[1].id, category='network',
                        building='3栋', room='303',
                        description='书桌网口能连上但网速极慢，下载只有几十 KB。',
                        appointment='工作日 19:00-21:00', status='submitted',
                        created_at=d[2] + timedelta(hours=2)),
            RepairOrder(order_no=make_no(d[1], 2), student_id=students[2].id, category='furniture',
                        building='6栋', room='515',
                        description='书桌抽屉滑轨卡死，抽屉拉不出来。',
                        appointment='周末 10:00-12:00', status='submitted',
                        created_at=d[1] + timedelta(hours=2)),
            RepairOrder(order_no=make_no(now - timedelta(hours=8)), student_id=students[4].id,
                        category='water', building='2栋', room='205',
                        description='卫生间洗手台下水缓慢，经常返味。',
                        appointment='随时', status='submitted',
                        created_at=now - timedelta(hours=8)),
        ]
        db.session.add_all(orders)
        db.session.flush()

        progress = [
            # 工单0：已评价（水电/王师傅）
            OrderProgress(order_id=orders[0].id, status='submitted', operator_id=students[0].id,
                          remark='学生提交报修工单', created_at=d[9]),
            OrderProgress(order_id=orders[0].id, status='assigned', operator_id=admin.id,
                          remark='系统自动派单给维修人员「王师傅」：按报修类型自动匹配工种',
                          created_at=d[9] + timedelta(hours=2)),
            OrderProgress(order_id=orders[0].id, status='repairing', operator_id=workers[0].id,
                          remark='已接单，更换水龙头阀芯', created_at=d[9] + timedelta(hours=3)),
            OrderProgress(order_id=orders[0].id, status='completed', operator_id=workers[0].id,
                          remark='维修完成。结果：更换新阀芯，测试无漏水', created_at=d[8]),
            OrderProgress(order_id=orders[0].id, status='rated', operator_id=students[0].id,
                          remark='学生完成评价', created_at=d[7]),
            # 工单1：已评价（水电/陈师傅）
            OrderProgress(order_id=orders[1].id, status='submitted', operator_id=students[3].id,
                          remark='学生提交报修工单', created_at=d[7]),
            OrderProgress(order_id=orders[1].id, status='assigned', operator_id=admin.id,
                          remark='系统自动派单给维修人员「陈师傅」：按报修类型自动匹配工种',
                          created_at=d[6]),
            OrderProgress(order_id=orders[1].id, status='repairing', operator_id=workers[4].id,
                          remark='已接单，更换插座面板', created_at=d[5] + timedelta(hours=2)),
            OrderProgress(order_id=orders[1].id, status='completed', operator_id=workers[4].id,
                          remark='维修完成。结果：更换新插座面板，通电测试正常', created_at=d[5]),
            OrderProgress(order_id=orders[1].id, status='rated', operator_id=students[3].id,
                          remark='学生完成评价', created_at=d[4]),
            # 工单2：已完成（家具/李师傅）
            OrderProgress(order_id=orders[2].id, status='submitted', operator_id=students[1].id,
                          remark='学生提交报修工单', created_at=d[8]),
            OrderProgress(order_id=orders[2].id, status='assigned', operator_id=admin.id,
                          remark='管理员将工单派发给维修人员「李师傅」', created_at=d[7]),
            OrderProgress(order_id=orders[2].id, status='repairing', operator_id=workers[1].id,
                          remark='已接单，需重新固定铰链', created_at=d[6] + timedelta(hours=4)),
            OrderProgress(order_id=orders[2].id, status='completed', operator_id=workers[1].id,
                          remark='维修完成。结果：更换铰链并加固；使用材料：铰链x2、螺丝若干',
                          created_at=d[6]),
            # 工单3：已完成（门窗/赵师傅，抢单）
            OrderProgress(order_id=orders[3].id, status='submitted', operator_id=students[8].id,
                          remark='学生提交报修工单', created_at=d[5]),
            OrderProgress(order_id=orders[3].id, status='repairing', operator_id=workers[3].id,
                          remark='维修人员「赵师傅」主动抢单，直接进入维修',
                          created_at=d[5] + timedelta(hours=2)),
            OrderProgress(order_id=orders[3].id, status='completed', operator_id=workers[3].id,
                          remark='维修完成。结果：更换窗户锁扣，开关顺畅', created_at=d[3]),
            # 工单4：已完成（水电/王师傅，今日）
            OrderProgress(order_id=orders[4].id, status='submitted', operator_id=students[7].id,
                          remark='学生提交报修工单', created_at=now - timedelta(hours=6)),
            OrderProgress(order_id=orders[4].id, status='assigned', operator_id=admin.id,
                          remark='管理员将工单派发给维修人员「王师傅」',
                          created_at=now - timedelta(hours=5)),
            OrderProgress(order_id=orders[4].id, status='repairing', operator_id=workers[0].id,
                          remark='已接单，更换进水软管', created_at=now - timedelta(hours=4)),
            OrderProgress(order_id=orders[4].id, status='completed', operator_id=workers[0].id,
                          remark='维修完成。结果：更换新软管，测试无渗漏',
                          created_at=now - timedelta(hours=2)),
            # 工单5：维修中（网络/张师傅）
            OrderProgress(order_id=orders[5].id, status='submitted', operator_id=students[2].id,
                          remark='学生提交报修工单', created_at=d[4]),
            OrderProgress(order_id=orders[5].id, status='assigned', operator_id=admin.id,
                          remark='系统自动派单给维修人员「张师傅」：按报修类型自动匹配工种',
                          created_at=d[3]),
            OrderProgress(order_id=orders[5].id, status='repairing', operator_id=workers[2].id,
                          remark='已接单，初步判断为端口故障，需更换模块',
                          created_at=d[3] + timedelta(hours=3)),
            # 工单6：维修中（水电/陈师傅，今日）
            OrderProgress(order_id=orders[6].id, status='submitted', operator_id=students[5].id,
                          remark='学生提交报修工单', created_at=now - timedelta(hours=4)),
            OrderProgress(order_id=orders[6].id, status='assigned', operator_id=admin.id,
                          remark='系统自动派单给维修人员「陈师傅」：按报修类型自动匹配工种',
                          created_at=now - timedelta(hours=3)),
            OrderProgress(order_id=orders[6].id, status='repairing', operator_id=workers[4].id,
                          remark='已接单，检查顶灯线路', created_at=now - timedelta(hours=2)),
            # 工单7：维修中（网络/吴师傅，抢单）
            OrderProgress(order_id=orders[7].id, status='submitted', operator_id=students[6].id,
                          remark='学生提交报修工单', created_at=d[2]),
            OrderProgress(order_id=orders[7].id, status='repairing', operator_id=workers[6].id,
                          remark='维修人员「吴师傅」主动抢单，直接进入维修',
                          created_at=d[2] + timedelta(hours=1)),
            # 工单8：待接单（家具/周师傅，今日）
            OrderProgress(order_id=orders[8].id, status='submitted', operator_id=students[4].id,
                          remark='学生提交报修工单', created_at=now - timedelta(hours=3)),
            OrderProgress(order_id=orders[8].id, status='assigned', operator_id=admin.id,
                          remark='管理员将工单派发给维修人员「周师傅」',
                          created_at=now - timedelta(hours=1)),
            # 工单9：待接单（综合/郑师傅）
            OrderProgress(order_id=orders[9].id, status='submitted', operator_id=students[9].id,
                          remark='学生提交报修工单', created_at=d[1]),
            OrderProgress(order_id=orders[9].id, status='assigned', operator_id=admin.id,
                          remark='管理员将工单派发给维修人员「郑师傅」',
                          created_at=now - timedelta(hours=4)),
            # 工单10-13：待派单
            OrderProgress(order_id=orders[10].id, status='submitted', operator_id=students[0].id,
                          remark='学生提交报修工单', created_at=d[3]),
            OrderProgress(order_id=orders[11].id, status='submitted', operator_id=students[1].id,
                          remark='学生提交报修工单', created_at=d[2] + timedelta(hours=2)),
            OrderProgress(order_id=orders[12].id, status='submitted', operator_id=students[2].id,
                          remark='学生提交报修工单', created_at=d[1] + timedelta(hours=2)),
            OrderProgress(order_id=orders[13].id, status='submitted', operator_id=students[4].id,
                          remark='学生提交报修工单', created_at=now - timedelta(hours=8)),
        ]
        db.session.add_all(progress)

        ratings = [
            Rating(order_id=orders[0].id, student_id=students[0].id, worker_id=workers[0].id,
                   speed_score=5, quality_score=5, comment='王师傅人很好，很快就修好了！',
                   created_at=d[7]),
            Rating(order_id=orders[1].id, student_id=students[3].id, worker_id=workers[4].id,
                   speed_score=4, quality_score=5, comment='响应很快，插座当天就换好了。',
                   created_at=d[4]),
        ]
        db.session.add_all(ratings)

        announcements = [
            Announcement(title='2026年冬季宿舍水电检修通知', content=(
                '各位同学：后勤处将于12月10日-12月20日对全校宿舍楼进行水电安全检修，'
                '期间部分楼层可能出现短时停水，请提前储水。如有问题请联系宿管。'),
                expire_at=now + timedelta(days=30), created_by=admin.id),
            Announcement(title='报修系统上线公告', content=(
                '宿舍报修与进度追踪系统正式上线！同学们可以在线提交报修申请，'
                '实时查看维修进度，维修完成后请对本次服务进行评价。'),
                created_by=admin.id),
        ]
        db.session.add_all(announcements)

        configs = [
            SystemConfig(config_key='auto_dispatch_enabled', config_value='1',
                         remark='自动派单开关 1开/0关'),
            SystemConfig(config_key='timeout_hours', config_value='48',
                         remark='工单超时预警阈值（小时）'),
            SystemConfig(config_key='followup_days', config_value='3',
                         remark='满意度自动回访提醒天数'),
        ]
        db.session.add_all(configs)

        knowledge_items = [
            Knowledge(category='water', created_by=admin.id,
                      title='水龙头关不紧一直滴水？先试试这三步',
                      content=('1. 关闭该水龙头下方的角阀（若有效），观察是否仍滴水；\n'
                               '2. 滴水多为阀芯密封圈老化，可先用扳手轻压阀芯观察是否缓解；\n'
                               '3. 若为混水阀漏水，请先关闭宿舍总阀并联系宿管。\n'
                               '以上操作无法解决时，请选择「水电维修」类型提交报修，并拍照说明漏水位置。')),
            Knowledge(category='electric', created_by=admin.id,
                      title='宿舍插座没电排查指南',
                      content=('1. 检查是否仅单个插座没电：换一个电器插入测试；\n'
                               '2. 查看宿舍配电箱内对应回路空气开关是否跳闸（开关在下方即为跳闸，可推回）；\n'
                               '3. 若推回后立即再次跳闸，请勿反复尝试，说明存在短路。\n'
                               '注意：严禁私拆插座面板！请选择「水电维修」类型报修并说明跳闸情况。')),
            Knowledge(category='network', created_by=admin.id,
                      title='宿舍网口连不上网自查流程',
                      content=('1. 确认网线两端插紧，观察网口指示灯是否亮起；\n'
                               '2. 用同一根网线换室友网口测试，判断是网线还是网口问题；\n'
                               '3. 登录校园网自助服务平台查看是否欠费或被禁用；\n'
                               '4. 若指示灯不亮且换线无效，可能是端口模块故障。\n'
                               '仍无法解决时，请选择「网络故障」类型报修，注明已做过上述排查。')),
            Knowledge(category='door', created_by=admin.id,
                      title='门窗五金松动/关不严的处理建议',
                      content=('1. 门窗锁扣松动：多为螺丝松脱，可尝试拧紧（宿舍一般无工具，建议直接报修）；\n'
                               '2. 窗户关不严有风声：检查密封条是否老化脱落；\n'
                               '3. 合页异响：切勿自行加油，以免污染墙面。\n'
                               '请选择「门窗问题」类型报修，写明具体是哪一扇门窗的问题。')),
            Knowledge(category='furniture', created_by=admin.id,
                      title='衣柜/书桌结构松动判断方法',
                      content=('1. 轻轻摇晃家具，判断松动部位是连接件（螺丝/偏心轮）还是板材开裂；\n'
                               '2. 连接件松动一般可现场加固，板材开裂需更换部件；\n'
                               '3. 上床下桌结构的床板异响请立即报修，不要继续使用。\n'
                               '请选择「家具损坏」类型报修，并注明家具位置（如：靠窗衣柜）。')),
            Knowledge(category='other', created_by=admin.id,
                      title='什么情况应该报「其他」类型？',
                      content=('以下情况请选择「其他」类型报修：\n'
                               '1. 阳台晾衣杆、置物架等非水电家具设施问题；\n'
                               '2. 墙面、天花板渗水或掉皮；\n'
                               '3. 无法归入现有类别的设施故障。\n'
                               '报修时请尽量描述问题出现的时间和位置，并附上现场照片。')),
        ]
        db.session.add_all(knowledge_items)
        db.session.commit()
        print('测试数据初始化完成：10名学生、8名维修人员、1名管理员、14个工单（覆盖全部状态）、2条公告、6条知识库条目')
        print('管理员账号 admin / admin123；维修人员 worker01-08 / 123456；学生 2405001-2405010 / 123456')


if __name__ == '__main__':
    main()
