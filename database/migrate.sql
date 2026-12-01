-- ============================================================
-- 宿舍报修与进度追踪系统 v2.0 创新功能迁移脚本
-- 新增：工单池抢单 / 自动派单规则 / 超时预警 / 日程日历
--       材料费用记录 / 区域就近派工 / 满意度自动回访 / 报修知识库
-- 使用方式：mysql -u root < database/migrate.sql
-- ============================================================
USE dorm_repair;

-- 1. 工单表新增字段
ALTER TABLE repair_order
  ADD COLUMN scheduled_date DATE DEFAULT NULL COMMENT '计划上门日期（维修人员接单时设定）' AFTER appointment,
  ADD COLUMN materials VARCHAR(500) DEFAULT NULL COMMENT '使用材料明细（完成时填写）' AFTER scheduled_date,
  ADD COLUMN cost DECIMAL(10,2) DEFAULT NULL COMMENT '材料费用（元，完成时填写）' AFTER materials,
  ADD COLUMN dispatch_type ENUM('manual','auto','grab') NOT NULL DEFAULT 'manual' COMMENT '派单方式：手动/自动/抢单' AFTER cost;

-- 2. 系统配置表（自动派单开关 / 超时阈值 / 回访天数）
CREATE TABLE IF NOT EXISTS system_config (
  id INT PRIMARY KEY AUTO_INCREMENT COMMENT '配置ID',
  config_key VARCHAR(50) NOT NULL UNIQUE COMMENT '配置键',
  config_value VARCHAR(200) NOT NULL COMMENT '配置值',
  remark VARCHAR(100) DEFAULT NULL COMMENT '说明',
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统配置表';

INSERT INTO system_config (config_key, config_value, remark) VALUES
  ('auto_dispatch_enabled', '1', '自动派单开关 1开/0关'),
  ('timeout_hours', '48', '工单超时预警阈值（小时）'),
  ('followup_days', '3', '满意度自动回访提醒天数')
ON DUPLICATE KEY UPDATE config_key = config_key;

-- 3. 报修知识库表
CREATE TABLE IF NOT EXISTS knowledge (
  id INT PRIMARY KEY AUTO_INCREMENT COMMENT '条目ID',
  category ENUM('water','electric','furniture','door','network','other') NOT NULL COMMENT '适用报修类型',
  title VARCHAR(100) NOT NULL COMMENT '标题',
  content TEXT NOT NULL COMMENT '自助排查内容',
  created_by INT NOT NULL COMMENT '创建人ID',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  CONSTRAINT fk_knowledge_user FOREIGN KEY (created_by) REFERENCES `user`(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='报修知识库表';

-- 4. 存量演示数据补充（新字段回填）
UPDATE repair_order SET materials = '阀芯x1', cost = 12.50 WHERE order_no = 'WX20261120001';
UPDATE repair_order SET materials = '铰链x2、螺丝若干', cost = 25.00 WHERE order_no = 'WX20261121001';
UPDATE repair_order SET scheduled_date = CURDATE() + INTERVAL 1 DAY WHERE order_no = 'WX20261125001';

-- 5. 知识库种子数据（创建人=1 系统管理员）
INSERT INTO knowledge (category, title, content, created_by) VALUES
  ('water', '水龙头关不紧一直滴水？先试试这三步',
   '1. 关闭该水龙头下方的角阀（若有效），观察是否仍滴水；\n2. 滴水多为阀芯密封圈老化，可先用扳手轻压阀芯观察是否缓解；\n3. 若为混水阀漏水，请先关闭宿舍总阀并联系宿管。\n以上操作无法解决时，请选择「水电维修」类型提交报修，并拍照说明漏水位置。', 1),
  ('electric', '宿舍插座没电排查指南',
   '1. 检查是否仅单个插座没电：换一个电器插入测试；\n2. 查看宿舍配电箱内对应回路空气开关是否跳闸（开关在下方即为跳闸，可推回）；\n3. 若推回后立即再次跳闸，请勿反复尝试，说明存在短路。\n注意：严禁私拆插座面板！请选择「水电维修」类型报修并说明跳闸情况。', 1),
  ('network', '宿舍网口连不上网自查流程',
   '1. 确认网线两端插紧，观察网口指示灯是否亮起；\n2. 用同一根网线换室友网口测试，判断是网线还是网口问题；\n3. 登录校园网自助服务平台查看是否欠费或被禁用；\n4. 若指示灯不亮且换线无效，可能是端口模块故障。\n仍无法解决时，请选择「网络故障」类型报修，注明已做过上述排查。', 1),
  ('door', '门窗五金松动/关不严的处理建议',
   '1. 门窗锁扣松动：多为螺丝松脱，可尝试拧紧（宿舍一般无工具，建议直接报修）；\n2. 窗户关不严有风声：检查密封条是否老化脱落；\n3. 合页异响：切勿自行加油，以免污染墙面。\n请选择「门窗问题」类型报修，写明具体是哪一扇门窗的问题。', 1),
  ('furniture', '衣柜/书桌结构松动判断方法',
   '1. 轻轻摇晃家具，判断松动部位是连接件（螺丝/偏心轮）还是板材开裂；\n2. 连接件松动一般可现场加固，板材开裂需更换部件；\n3. 上床下桌结构的床板异响请立即报修，不要继续使用。\n请选择「家具损坏」类型报修，并注明家具位置（如：靠窗衣柜）。', 1),
  ('other', '什么情况应该报「其他」类型？',
   '以下情况请选择「其他」类型报修：\n1. 阳台晾衣杆、置物架等非水电家具设施问题；\n2. 墙面、天花板渗水或掉皮；\n3. 无法归入现有类别的设施故障。\n报修时请尽量描述问题出现的时间和位置，并附上现场照片。', 1);
