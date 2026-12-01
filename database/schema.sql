-- 宿舍报修与进度追踪系统 建表脚本
CREATE DATABASE IF NOT EXISTS dorm_repair DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE dorm_repair;

-- 1. 用户表
CREATE TABLE IF NOT EXISTS `user` (
  id INT PRIMARY KEY AUTO_INCREMENT COMMENT '用户ID',
  username VARCHAR(50) NOT NULL UNIQUE COMMENT '用户名/学号',
  password VARCHAR(255) NOT NULL COMMENT '密码(bcrypt加密)',
  role ENUM('student','worker','admin') NOT NULL COMMENT '角色',
  name VARCHAR(50) NOT NULL COMMENT '真实姓名',
  phone VARCHAR(20) DEFAULT NULL COMMENT '联系方式',
  building VARCHAR(20) DEFAULT NULL COMMENT '楼栋号(学生)',
  room VARCHAR(20) DEFAULT NULL COMMENT '房间号(学生)',
  specialty VARCHAR(50) DEFAULT NULL COMMENT '工种(维修人员)',
  area VARCHAR(50) DEFAULT NULL COMMENT '负责区域(维修人员)',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '账号状态 1启用/0禁用',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  INDEX idx_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- 2. 工单表
CREATE TABLE IF NOT EXISTS repair_order (
  id INT PRIMARY KEY AUTO_INCREMENT COMMENT '工单ID',
  order_no VARCHAR(30) NOT NULL UNIQUE COMMENT '工单编号 WX20261129001',
  student_id INT NOT NULL COMMENT '报修学生ID',
  worker_id INT DEFAULT NULL COMMENT '指派维修人员ID',
  category ENUM('water','electric','furniture','door','network','other') NOT NULL COMMENT '报修类型',
  building VARCHAR(20) NOT NULL COMMENT '楼栋号',
  room VARCHAR(20) NOT NULL COMMENT '房间号',
  description TEXT NOT NULL COMMENT '故障描述',
  appointment VARCHAR(50) DEFAULT NULL COMMENT '预约时段',
  scheduled_date DATE DEFAULT NULL COMMENT '计划上门日期（维修人员接单时设定）',
  materials VARCHAR(500) DEFAULT NULL COMMENT '使用材料明细（完成时填写）',
  cost DECIMAL(10,2) DEFAULT NULL COMMENT '材料费用（元，完成时填写）',
  dispatch_type ENUM('manual','auto','grab') NOT NULL DEFAULT 'manual' COMMENT '派单方式：手动/自动/抢单',
  status ENUM('submitted','assigned','repairing','completed','rated') NOT NULL DEFAULT 'submitted' COMMENT '状态',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '提交时间',
  assigned_at DATETIME DEFAULT NULL COMMENT '派单时间',
  completed_at DATETIME DEFAULT NULL COMMENT '完成时间',
  INDEX idx_status (status),
  INDEX idx_student (student_id),
  INDEX idx_worker (worker_id),
  CONSTRAINT fk_order_student FOREIGN KEY (student_id) REFERENCES `user`(id),
  CONSTRAINT fk_order_worker FOREIGN KEY (worker_id) REFERENCES `user`(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='工单表';

-- 3. 工单图片表
CREATE TABLE IF NOT EXISTS order_image (
  id INT PRIMARY KEY AUTO_INCREMENT COMMENT '图片ID',
  order_id INT NOT NULL COMMENT '工单ID',
  image_path VARCHAR(255) NOT NULL COMMENT '图片路径',
  type ENUM('report','repair') NOT NULL DEFAULT 'report' COMMENT '报修图/维修后图',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_order (order_id),
  CONSTRAINT fk_image_order FOREIGN KEY (order_id) REFERENCES repair_order(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='工单图片表';

-- 4. 工单进度记录表
CREATE TABLE IF NOT EXISTS order_progress (
  id INT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
  order_id INT NOT NULL COMMENT '工单ID',
  status VARCHAR(20) NOT NULL COMMENT '状态变更值',
  operator_id INT NOT NULL COMMENT '操作人ID',
  remark TEXT COMMENT '备注/说明',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间',
  INDEX idx_order (order_id),
  CONSTRAINT fk_progress_order FOREIGN KEY (order_id) REFERENCES repair_order(id) ON DELETE CASCADE,
  CONSTRAINT fk_progress_operator FOREIGN KEY (operator_id) REFERENCES `user`(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='工单进度记录表';

-- 5. 评价表
CREATE TABLE IF NOT EXISTS rating (
  id INT PRIMARY KEY AUTO_INCREMENT COMMENT '评价ID',
  order_id INT NOT NULL UNIQUE COMMENT '工单ID',
  student_id INT NOT NULL COMMENT '评价学生ID',
  worker_id INT NOT NULL COMMENT '被评价维修人员ID',
  speed_score TINYINT NOT NULL COMMENT '响应速度评分1-5',
  quality_score TINYINT NOT NULL COMMENT '维修质量评分1-5',
  comment TEXT COMMENT '文字评价',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '评价时间',
  CONSTRAINT fk_rating_order FOREIGN KEY (order_id) REFERENCES repair_order(id) ON DELETE CASCADE,
  CONSTRAINT fk_rating_student FOREIGN KEY (student_id) REFERENCES `user`(id),
  CONSTRAINT fk_rating_worker FOREIGN KEY (worker_id) REFERENCES `user`(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='评价表';

-- 6. 公告表
CREATE TABLE IF NOT EXISTS announcement (
  id INT PRIMARY KEY AUTO_INCREMENT COMMENT '公告ID',
  title VARCHAR(100) NOT NULL COMMENT '标题',
  content TEXT NOT NULL COMMENT '内容',
  expire_at DATETIME DEFAULT NULL COMMENT '过期时间',
  created_by INT NOT NULL COMMENT '发布人ID',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '发布时间',
  CONSTRAINT fk_announce_user FOREIGN KEY (created_by) REFERENCES `user`(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='公告表';

-- 7. 系统配置表（自动派单开关/超时阈值/回访天数）
CREATE TABLE IF NOT EXISTS system_config (
  id INT PRIMARY KEY AUTO_INCREMENT COMMENT '配置ID',
  config_key VARCHAR(50) NOT NULL UNIQUE COMMENT '配置键',
  config_value VARCHAR(200) NOT NULL COMMENT '配置值',
  remark VARCHAR(100) DEFAULT NULL COMMENT '说明',
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统配置表';

-- 8. 报修知识库表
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
