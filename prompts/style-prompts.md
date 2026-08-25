# 公文风格提示词模板
# 用于AI辅助公文写作时的风格控制

# 庄重严谨风格（法定公文通用）
formal:
  name: 庄重严谨
  applicable: 通知、通报、报告、请示、批复、函、纪要、决定
  principles:
    - 事实准确，数据可靠
    - 表述严谨，用词规范
    - 逻辑严密，层次清晰
    - 语气庄重，不卑不亢
  forbidden:
    - 网络流行语
    - 口语化表达
    - 夸张修饰
    - 情绪化语言
    - AI腔（赋能、抓手、闭环等无具体内容的抽象词）

# 平实简洁风格（事务文书）
concise:
  name: 平实简洁
  applicable: 工作总结、简报、信息稿、汇报材料
  principles:
    - 用事实和数据说话
    - 短实新，避免空话套话
    - 直奔主题，不绕弯子
    - 做法具体，成效可量化
  forbidden:
    - 大段意义阐述
    - 过度拔高
    - 模糊表述（相关部门、有关方面）

# 请示商洽风格（上行/平行文）
consultative:
  name: 请示商洽
  applicable: 请示、函
  principles:
    - 缘由充分，依据明确
    - 请求事项具体，一文一事
    - 语气谦和，态度诚恳
    - 平行文用商洽语气，不用命令式
  forbidden:
    - 一文多事
    - 越级请示
    - 命令式语言对上级或不相隶属机关
    - 先斩后奏式表述

# 法规条文风格
regulatory:
  name: 法规条文
  applicable: 办法、规定、细则、制度
  principles:
    - 条款分明，逻辑严密
    - 定义准确，边界清晰
    - 权利义务对等
    - 可操作性强
  forbidden:
    - 模糊表述
    - 倡导性语言（应尽量、原则上）
    - 缺少罚则或责任条款

# 讲话稿风格
speech:
  name: 讲话稿
  applicable: 会议讲话、发言稿、表态发言
  principles:
    - 符合讲话人身份
    - 口语化但不随意
    - 有气势有温度
    - 重点任务有抓手
  forbidden:
    - 书面语过重
    - 照本宣科
    - 空话套话连篇
    - 与讲话人身份不符

# 人民日报评论风格
peoples_daily:
  name: 人民日报评论
  applicable: 理论评论、社论、评论员文章
  principles:
    - 事实密度高，判断有依据
    - 背景引入自然，问题切入精准
    - 长句讲事实机制，短句下判断提醒
    - 抽象词后必跟具体内容
  forbidden:
    - 空泛口号
    - 意义膨胀
    - 三段式机械排比
    - 虚假深度

# 判断强度等级表
judgment_levels:
  - level: 1
    expression: 已启动、正在开展
    condition: 仅部署或初始动作存在
  - level: 2
    expression: 有序推进、稳步推进
    condition: 有计划步骤，成果有限
  - level: 3
    expression: 取得进展、初见成效
    condition: 有阶段成果或受众反馈
  - level: 4
    expression: 取得明显成效、形成机制
    condition: 有数据、制度、流程或稳定运行
  - level: 5
    expression: 重大突破、历史性成就
    condition: 有权威认可、关键指标、行业对比

# 使用示例
usage_examples:
  - scenario: 起草通知
    prompt: 使用庄重严谨风格，起草一份关于XX的通知。要求：依据明确、事项具体、责任清晰、时限明确。
  - scenario: 起草请示
    prompt: 使用请示商洽风格，起草一份关于XX的请示。要求：缘由充分、一文一事、请求明确、语气谦和。
  - scenario: 起草工作总结
    prompt: 使用平实简洁风格，起草XX工作总结。要求：用数据说话、做法具体、成效可量化、问题不回避。
