"""
文种规范注册表
整合24种公文类型的定义、结构、写作规范、易混淆点
来源：official-document-skill + gongwen-skill
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional


@dataclass
class DocTypeSpec:
    """文种规格"""
    code: str                    # 文种代码
    name: str                    # 文种名称
    category: str                # 类别：法定公文/事务文书
    relationship: str            # 行文关系：上行/下行/平行/面向公众/内部
    structure: List[str]         # 标准结构
    closing: str                 # 标准结语
    key_points: List[str]        # 写作要点
    constraints: List[str]       # 约束条件
    confusions: List[str]        # 易混淆点


# 法定公文（15种，根据《党政机关公文处理工作条例》）
LEGAL_DOC_TYPES = [
    DocTypeSpec(
        code="notice", name="通知", category="法定公文", relationship="下行/平行",
        structure=["依据/背景", "通知事项", "工作要求", "执行时限"],
        closing="特此通知。",
        key_points=["明确对象、事项、责任", "平行通知避免命令口吻", "时限要求具体"],
        constraints=[],
        confusions=["通知vs通告：内部办理多用通知，面向社会公开遵守多用通告"],
    ),
    DocTypeSpec(
        code="bulletin", name="通报", category="法定公文", relationship="下行",
        structure=["事实", "评价/原因", "决定/要求"],
        closing="",
        key_points=["事实准确", "评价克制，避免情绪化", "表彰/批评/传达三类各有侧重"],
        constraints=[],
        confusions=[],
    ),
    DocTypeSpec(
        code="report", name="报告", category="法定公文", relationship="上行",
        structure=["情况", "做法", "成效", "问题", "下一步"],
        closing="特此报告。",
        key_points=["不夹带请示事项", "用事实和数据说话", "问题不回避"],
        constraints=["不得夹带请示事项"],
        confusions=["请示vs报告：有请求批准就是请示，只汇报情况就是报告"],
    ),
    DocTypeSpec(
        code="request", name="请示", category="法定公文", relationship="上行",
        structure=["缘由", "依据/困难", "请求事项", "请求语"],
        closing="妥否，请批示。",
        key_points=["一文一事", "一般只送一个主送机关", "缘由充分，事项明确"],
        constraints=["一文一事", "一般只送一个主送机关", "不得越级请示"],
        confusions=["请示vs报告：有请求批准就是请示"],
    ),
    DocTypeSpec(
        code="reply", name="批复", category="法定公文", relationship="下行",
        structure=["引述来文", "批复意见", "要求"],
        closing="此复。",
        key_points=["明确同意/不同意及依据", "不含糊", "引述来文要准确"],
        constraints=[],
        confusions=["批复vs复函：有隶属关系用批复，不相隶属用函"],
    ),
    DocTypeSpec(
        code="letter", name="函", category="法定公文", relationship="平行",
        structure=["来由", "事项", "希望/回复"],
        closing="特此函告。",
        key_points=["语气平等、礼貌", "商洽/询问/答复/请批四类", "盼复用于请批函"],
        constraints=[],
        confusions=["批复vs复函：不相隶属单位之间答复用函"],
    ),
    DocTypeSpec(
        code="minutes", name="纪要", category="法定公文", relationship="下行/内部",
        structure=["会议概况", "议定事项", "落实要求"],
        closing="",
        key_points=["写'会议认为/指出/要求'", "不写流水账", "提炼议定事项可执行"],
        constraints=[],
        confusions=["纪要vs会议记录：纪要提炼议定事项，记录是原始过程材料"],
    ),
    DocTypeSpec(
        code="decision", name="决定", category="法定公文", relationship="下行",
        structure=["依据/事实", "决定事项", "执行要求"],
        closing="",
        key_points=["权威、明确", "适合较重大事项", "奖惩决定要事实清楚"],
        constraints=[],
        confusions=[],
    ),
    DocTypeSpec(
        code="announcement", name="通告", category="法定公文", relationship="下行/面向社会",
        structure=["依据", "通告事项", "生效/执行要求"],
        closing="特此通告。",
        key_points=["面向社会或特定范围", "条款清楚", "可附处罚条款"],
        constraints=[],
        confusions=["通知vs通告：面向社会公开遵守多用通告"],
    ),
    DocTypeSpec(
        code="proclamation", name="公告", category="法定公文", relationship="面向国内外",
        structure=["事项", "说明"],
        closing="",
        key_points=["级别和事项通常较高", "慎用", "向国内外宣布重要事项"],
        constraints=[],
        confusions=[],
    ),
    DocTypeSpec(
        code="opinion", name="意见", category="法定公文", relationship="上行/下行/平行",
        structure=["背景意义", "总体要求", "具体意见"],
        closing="",
        key_points=["政策性较强", "可上行下行平行", "见解和处理办法并重"],
        constraints=[],
        confusions=[],
    ),
    DocTypeSpec(
        code="motion", name="议案", category="法定公文", relationship="政府向人大",
        structure=["案由", "方案/依据", "提请审议"],
        closing="",
        key_points=["注意法定主体和程序", "政府向人大或人大常委会提请审议"],
        constraints=["法定主体限制"],
        confusions=[],
    ),
]


# 党务公文特色文种（5种，整合自 white-moonkui/government-doc-writing）
PARTY_DOC_TYPES = [
    DocTypeSpec(
        code="party_work_report", name="党建工作报告", category="党务公文", relationship="上行",
        structure=["总体情况", "主要工作及成效", "存在的主要问题", "下一步工作打算"],
        closing="特此报告。",
        key_points=["以习近平新时代中国特色社会主义思想为指导", "党建与业务深度融合", "履行管党治党主体责任"],
        constraints=[],
        confusions=[],
    ),
    DocTypeSpec(
        code="democratic_life", name="民主生活会对照检查材料", category="党务公文", relationship="内部",
        structure=["存在的主要问题", "产生问题的原因剖析", "今后努力方向和整改措施"],
        closing="",
        key_points=["对照方面：理论学习、政治素质、能力本领、担当作为、工作作风、廉洁自律", "问题要具体", "整改措施可操作"],
        constraints=[],
        confusions=["民主生活会vs组织生活会：民主生活会是领导干部，组织生活会是支部全体党员"],
    ),
    DocTypeSpec(
        code="party_lecture", name="党课讲稿", category="党务公文", relationship="下行/内部",
        structure=["引言", "主要内容", "结语号召"],
        closing="",
        key_points=["面向党员的理论宣讲或思想教育", "理论联系实际", "有感染力"],
        constraints=[],
        confusions=[],
    ),
    DocTypeSpec(
        code="discipline_inspection", name="纪检监察文书", category="党务公文", relationship="下行/内部",
        structure=["事实", "性质认定", "处理决定", "要求"],
        closing="",
        key_points=["通报、处分决定、廉政报告等", "事实清楚，证据确凿", "定性准确"],
        constraints=[],
        confusions=[],
    ),
    DocTypeSpec(
        code="theme_education", name="主题教育材料", category="党务公文", relationship="内部",
        structure=["总体要求", "目标任务", "工作安排", "组织领导", "整改台账"],
        closing="",
        key_points=["方案、总结、整改台账等", "紧扣主题", "学查改贯通"],
        constraints=[],
        confusions=[],
    ),
]

# 事务文书（常用9种 + 扩展5种）
PRACTICAL_DOC_TYPES = [
    DocTypeSpec(
        code="work_plan", name="工作方案", category="事务文书", relationship="内部",
        structure=["目标要求", "重点任务", "实施步骤", "责任分工", "保障措施"],
        closing="",
        key_points=["重'如何组织实施专项任务'", "时间节点明确", "责任到部门到人"],
        constraints=[],
        confusions=["方案vs计划：方案重组织实施，计划重未来做什么"],
    ),
    DocTypeSpec(
        code="work_summary", name="工作总结", category="事务文书", relationship="上行/内部",
        structure=["总体情况", "主要做法", "成效经验", "问题不足", "下步安排"],
        closing="",
        key_points=["用数据说话", "经验提炼有深度", "问题不回避"],
        constraints=[],
        confusions=[],
    ),
    DocTypeSpec(
        code="brief", name="简报", category="事务文书", relationship="内部",
        structure=["导语", "主要做法", "阶段成效", "经验启示"],
        closing="",
        key_points=["短、实、新", "快速反映情况", "导语点明核心"],
        constraints=[],
        confusions=[],
    ),
    DocTypeSpec(
        code="speech", name="讲话稿", category="事务文书", relationship="下行/内部",
        structure=["称谓", "开场", "形势认识", "重点任务", "落实要求", "收束"],
        closing="",
        key_points=["符合讲话人身份", "口语化但不随意", "重点任务有抓手"],
        constraints=[],
        confusions=[],
    ),
    DocTypeSpec(
        code="research_report", name="调研报告", category="事务文书", relationship="上行/内部",
        structure=["调研背景", "现状", "问题原因", "对策建议"],
        closing="",
        key_points=["建议与问题对应", "数据支撑", "原因分析有深度"],
        constraints=[],
        confusions=[],
    ),
    DocTypeSpec(
        code="proposal", name="倡议书", category="事务文书", relationship="面向群体",
        structure=["背景意义", "倡议事项", "号召"],
        closing="",
        key_points=["热情但不空泛", "倡议事项具体可执行", "号召力强"],
        constraints=[],
        confusions=[],
    ),
    DocTypeSpec(
        code="public_letter", name="公开信", category="事务文书", relationship="面向特定群体",
        structure=["称谓", "共情/说明", "事项内容", "期待"],
        closing="",
        key_points=["称谓明确", "先共情再提事项", "结尾表达期待"],
        constraints=[],
        confusions=[],
    ),
    DocTypeSpec(
        code="thank_letter", name="感谢信", category="事务文书", relationship="平行/上行",
        structure=["具体事迹", "影响意义", "感谢敬意"],
        closing="此致 敬礼！",
        key_points=["具体事迹，避免泛泛而谈", "影响意义真实", "情感真挚"],
        constraints=[],
        confusions=[],
    ),
    DocTypeSpec(
        code="policy_interpretation", name="政策解读", category="事务文书", relationship="面向公众",
        structure=["政策依据", "核心变化", "适用对象", "办理流程", "问答提示"],
        closing="",
        key_points=["口径准确", "核心变化突出", "办理流程清晰"],
        constraints=[],
        confusions=[],
    ),
]


class DocTypeRegistry:
    """
    文种规范注册表
    提供文种查询、结构获取、易混淆点对照
    """

    def __init__(self):
        self._registry: Dict[str, DocTypeSpec] = {}
        for spec in LEGAL_DOC_TYPES + PARTY_DOC_TYPES + PRACTICAL_DOC_TYPES:
            self._registry[spec.code] = spec

    def get(self, code: str) -> Optional[DocTypeSpec]:
        """根据代码获取文种规格"""
        return self._registry.get(code)

    def get_by_name(self, name: str) -> Optional[DocTypeSpec]:
        """根据名称获取文种规格"""
        for spec in self._registry.values():
            if spec.name == name or name in spec.name:
                return spec
        return None

    def list_all(self) -> List[DocTypeSpec]:
        """列出所有文种"""
        return list(self._registry.values())

    def list_by_category(self, category: str) -> List[DocTypeSpec]:
        """按类别列出文种"""
        return [s for s in self._registry.values() if s.category == category]

    def list_by_relationship(self, relationship: str) -> List[DocTypeSpec]:
        """按行文关系列出文种"""
        return [s for s in self._registry.values() if relationship in s.relationship]

    def get_confusion_matrix(self) -> List[Dict[str, str]]:
        """获取易混淆文种对照表"""
        result = []
        for spec in self._registry.values():
            for confusion in spec.confusions:
                result.append({"type": spec.name, "confusion": confusion})
        return result

    def suggest_type(self, relationship: str, purpose: str) -> List[DocTypeSpec]:
        """
        根据行文关系和用途推荐文种

        Args:
            relationship: 行文关系（上行/下行/平行/面向公众）
            purpose: 用途关键词

        Returns:
            推荐的文种列表
        """
        candidates = self.list_by_relationship(relationship)
        if purpose:
            purpose = purpose.lower()
            scored = []
            for spec in candidates:
                score = 0
                if purpose in spec.name:
                    score += 10
                if any(purpose in kp for kp in spec.key_points):
                    score += 5
                if any(purpose in s for s in spec.structure):
                    score += 3
                if score > 0:
                    scored.append((score, spec))
            scored.sort(key=lambda x: -x[0])
            return [s for _, s in scored]
        return candidates
