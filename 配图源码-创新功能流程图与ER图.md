# 《创新功能说明文档》配图源码（图 1 / 图 2）

> **用途**：重绘参考。以下为 Mermaid 源码，可在 Typora、VS Code（Mermaid 预览插件）或 [mermaid.live](https://mermaid.live) 中直接粘贴预览。
> 对应文档：《创新功能说明文档.md》第 4 节（新工单全流程）与第 3.4 节（新版 E-R 图）。
> 与 v1.0《系统需求分析报告》图 3-2 / 图 3-3 画法风格保持一致。

## 图 1 v2.0 创新工单调度全流程图（泳道）

```mermaid
flowchart TD
    subgraph S["学生"]
        A0["报修前：查知识库自助排查<br/>（创新8：减少无效工单）"]
        A1["提交报修"]
        A8["查看进度/材料费用<br/>（创新5：费用透明）"]
        A9["评价维修服务"]
        A10["超3天未评价<br/>首页自动回访提醒<br/>（创新7）"]
    end

    subgraph SYS["系统"]
        B1{"自动派单开关<br/>（system_config）"}
        B2["自动派单引擎<br/>类型→工种 + 区域就近 + 在手最少<br/>（创新2 + 创新6）"]
        B3["工单池"]
        B4{"有匹配工种的维修人员？"}
    end

    subgraph M["管理员"]
        C1["手动派单<br/>（区域就近推荐排序）"]
        C2["一键批量自动派单"]
        C3["超时预警<br/>48h未派/未接红色高亮<br/>（创新3）"]
    end

    subgraph W["维修人员"]
        D1["工单池抢单<br/>（创新1：抢单即接单，<br/>直接进入维修中）"]
        D2["接单：设定计划上门日期<br/>（创新4）"]
        D3["拒单（填原因）→ 退回工单池"]
        D4["维修中：更新进度"]
        D5["完成：填写结果/材料/费用"]
        D6["日程日历<br/>日/周/月视图<br/>（创新4）"]
    end

    A0 -->|无法自行解决| A1
    A1 --> B1
    B1 -->|开启| B2
    B2 --> B4
    B4 -->|是| E1["工单派发成功<br/>dispatch_type=auto"]
    B4 -->|否| B3
    B1 -->|关闭| B3

    B3 --> C1
    B3 --> C2
    B3 --> D1
    B3 --> C3
    C2 --> B2
    C1 --> E2["工单派发成功<br/>dispatch_type=manual"]
    D1 --> E3["抢单成功 dispatch_type=grab<br/>（直接进入维修中）"]

    E1 --> D2
    E2 --> D2
    E3 --> D4
    D2 --> D6
    D2 -->|拒单| D3
    D3 --> B3
    D2 -->|接单| D4
    D4 --> D5
    D5 --> A8
    A8 --> A9
    A9 --> F1(("工单关闭<br/>status=rated"))
    A9 -.->|未评价超3天| A10
    A10 --> A9
```

**重绘说明：**

1. 五个泳道：学生 / 系统 / 管理员 / 维修人员 /（终点）工单关闭；手绘时建议横向泳道图；
2. 三条派单通道：自动派单（auto）与手动派单（manual）汇聚到「接单」节点；抢单（grab）**跳过接单环节**，直接进入「维修中」，对应工单表 `dispatch_type` 字段；
3. 虚线箭头（A9 -.-> A10）表示「未评价超时」的自动回访触发路径；
4. 超时预警（C3）作用于工单池的存量工单，与三条派单通道并行发生。

## 图 2 v2.0 系统数据模型 E-R 图（8 实体）

```mermaid
erDiagram
    USER ||--o{ REPAIR_ORDER : "提交（学生）"
    USER ||--o{ REPAIR_ORDER : "被指派处理（维修人员）"
    REPAIR_ORDER ||--o{ ORDER_IMAGE : "包含"
    REPAIR_ORDER ||--o{ ORDER_PROGRESS : "产生"
    REPAIR_ORDER ||--o| RATING : "对应"
    USER ||--o{ RATING : "发起（学生）"
    USER ||--o{ ANNOUNCEMENT : "发布（管理员）"
    USER ||--o{ KNOWLEDGE : "创建（管理员）"

    USER {
        int id PK "用户ID"
        varchar username UK "用户名/学号，唯一"
        varchar password "bcrypt加密密码"
        varchar role "角色：student/worker/admin"
        varchar name "真实姓名"
        varchar phone "联系方式"
        varchar building "楼栋号（学生）"
        varchar room "房间号（学生）"
        varchar specialty "工种（维修人员）"
        varchar area "负责区域（维修人员，v2.0用于就近派工）"
        tinyint status "1启用/0禁用"
        datetime created_at "创建时间"
    }

    REPAIR_ORDER {
        int id PK "工单ID"
        varchar order_no UK "工单编号，如WX20261129001"
        int student_id FK "报修学生"
        int worker_id FK "指派维修人员，可空"
        varchar category "报修类型"
        varchar building "楼栋号（报修时快照）"
        varchar room "房间号（报修时快照）"
        text description "故障描述，不超500字"
        varchar appointment "预约时段"
        date scheduled_date "计划上门日期（v2.0新增，日程日历）"
        varchar materials "使用材料明细（v2.0新增）"
        decimal cost "材料费用（v2.0新增，学生可见）"
        varchar dispatch_type "派单方式 manual/auto/grab（v2.0新增）"
        varchar status "工单状态"
        datetime created_at "提交时间"
        datetime assigned_at "派单时间"
        datetime completed_at "完成时间"
    }

    ORDER_IMAGE {
        int id PK "图片ID"
        int order_id FK "关联工单"
        varchar image_path "图片存储路径"
        varchar type "report报修图/repair维修后图"
    }

    ORDER_PROGRESS {
        int id PK "记录ID"
        int order_id FK "关联工单"
        varchar status "状态变更值"
        int operator_id FK "操作人"
        text remark "备注/说明，可空"
        datetime created_at "操作时间"
    }

    RATING {
        int id PK "评价ID"
        int order_id UK "关联工单，一单一评（外键）"
        int student_id FK "评价学生"
        int worker_id FK "被评价维修人员"
        tinyint speed_score "速度评分1-5"
        tinyint quality_score "质量评分1-5"
        text comment "文字评价，可空"
        datetime created_at "评价时间"
    }

    ANNOUNCEMENT {
        int id PK "公告ID"
        varchar title "公告标题"
        text content "公告内容"
        datetime expire_at "过期时间，可空"
        int created_by FK "发布人"
        datetime created_at "发布时间"
    }

    SYSTEM_CONFIG {
        int id PK "配置ID"
        varchar config_key UK "配置键，唯一"
        varchar config_value "配置值"
        varchar remark "说明"
        datetime updated_at "更新时间"
    }

    KNOWLEDGE {
        int id PK "条目ID"
        varchar category "适用报修类型"
        varchar title "标题"
        text content "自助排查内容"
        int created_by FK "创建人"
        datetime created_at "创建时间"
        datetime updated_at "更新时间"
    }
```

**与 v1.0 E-R 图（图 3-3）的差异对照：**

| 变更 | 内容 | 驱动功能 |
|------|------|---------|
| 新增实体 | SYSTEM_CONFIG（系统配置） | 自动派单开关 / 超时阈值 / 回访天数（创新2、3、7） |
| 新增实体 | KNOWLEDGE（报修知识库） | 自助排查指南（创新8） |
| 新增联系 | USER 1:N KNOWLEDGE「创建（管理员）」 | 知识库管理留痕 |
| 实体扩展 | REPAIR_ORDER 新增 scheduled_date / materials / cost / dispatch_type 四个属性 | 日程日历（创新4）、费用透明（创新5）、派单方式留痕（创新1、2） |
| 实体扩展 | USER 的 area 属性标注 v2.0 用途 | 区域就近派工（创新6） |
| 独立实体 | SYSTEM_CONFIG 不与业务表建外键（纯键值配置） | — |

**重绘注意：**

1. SYSTEM_CONFIG 为独立实体，与其他实体无联系，Chen 画法可单独放置在图角落；
2. REPAIR_ORDER 的四个 v2.0 新属性建议在属性名旁加 * 号或版本标注，突出迭代关系；
3. 其余 6 个实体与 v1.0 图 3-3 完全一致，重绘时可直接复用原图。
