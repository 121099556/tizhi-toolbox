"""
公文风格指南
整合人民日报风格表达、反AI写作标准、段落功能规范
来源：official-document-skill + Humanizer-zh
"""

from dataclasses import dataclass
from typing import List, Dict, Tuple
import re


@dataclass
class StyleRule:
    """风格规则"""
    category: str       # 规则类别
    name: str           # 规则名称
    description: str    # 规则描述
    positive: str       # 正面示例
    negative: str       # 反面示例


class StyleGuide:
    """
    公文风格指南
    提供人民日报风格表达规范、反AI写作标准、段落功能指导
    """

    def __init__(self):
        self._init_rules()

    def _init_rules(self):
        """初始化风格规则"""
        self.fact_density_rules = [
            StyleRule(
                category="事实密度", name="删除空洞口号",
                description="删除形容词和四字口号后，段落仍应回答：谁做什么、怎么做、做到什么程度",
                positive="我单位将办事材料由12项压减至5项，新增线上预审入口，减少群众现场补交材料次数。",
                negative="我单位持续优化服务能力，推动工作提质增效。",
            ),
        ]

        self.judgment_rules = [
            (1, "已启动、正在开展", "仅部署或初始动作存在"),
            (2, "有序推进、稳步推进", "有计划步骤，成果有限"),
            (3, "取得进展、初见成效", "有阶段成果或受众反馈"),
            (4, "取得明显成效、形成机制", "有数据、制度、流程或稳定运行"),
            (5, "重大突破、历史性成就", "有权威认可、关键指标、行业对比"),
        ]

        self.ai_vocabulary = [
            "此外", "与……保持一致", "至关重要", "深入探讨", "强调", "持久的",
            "增强", "培养", "获得", "突出", "相互作用", "复杂/复杂性", "关键",
            "格局", "关键性的", "展示", "织锦", "证明", "宝贵的", "充满活力的",
            "赋能", "聚力", "抓手", "体系", "生态", "闭环", "协同", "提质增效",
            "走深走实", "落地见效", "凝心聚力",
        ]

        self.abstract_word_rules = {
            "高质量发展": ("发展目标、产业升级、综合成果", "单一小任务或常规通知", "指标、项目、质量变化"),
            "赋能": ("技术/平台/金融实际支持", "无明确工具或对象", "对象和方法"),
            "抓手": ("解释实施载体", "无项目/制度/平台", "具体载体名称"),
            "闭环": ("发现-处理-反馈-审查全流程", "无反馈步骤", "闭环步骤"),
            "协同": ("跨部门/层级/区域协作", "单一部门工作", "谁协同谁"),
        }

        self.structure_patterns = [
            ("背景引入式", "现实/政策背景→对象说明→基本判断→事实→经验",
             "报告、总结、调研报告、讲话开场", "背景过大脱离本单位工作"),
            ("问题切入式", "问题/不足→原因拆解→事实→方向",
             "调研报告、整改报告、专题报告", "只说'坚持问题导向'无真实问题"),
            ("成果总结式", "工作基础→主要做法→阶段成果→经验→下一步",
             "总结、报告、简报", "判断强于证据"),
            ("政策解读式", "政策依据→核心要求→任务拆解→实施保障",
             "方案、实施意见、通知附件", "重排政策文字未转化为本地任务"),
            ("行动部署式", "形势判断→目标→重点措施→责任机制→时限",
             "方案、通知、会议部署", "连续'要……'动词无宾语"),
        ]

    def check_fact_density(self, text: str) -> Tuple[bool, str]:
        """
        检查事实密度

        Returns:
            (是否合格, 问题描述)
        """
        # 去除标点和空格后的字符数
        clean = re.sub(r'[，。、；：""''（）【】\s]', '', text)
        if len(clean) < 10:
            return True, ""

        # 检查是否只有抽象词没有具体内容
        has_number = bool(re.search(r'\d', text))
        has_verb = bool(re.search(r'(压减|新增|减少|建立|完善|推进|落实|开展|组织|制定|出台)', text))
        has_subject = bool(re.search(r'(我单位|本部门|各单位|XX局|XX委)', text))

        if not has_number and not has_verb and not has_subject:
            return False, "段落缺乏具体事实，建议补充数据、动作或主体"

        return True, ""

    def check_judgment_strength(self, text: str) -> Tuple[int, str]:
        """
        评估判断强度等级

        Returns:
            (建议等级, 当前使用的表述)
        """
        for level, expr, condition in reversed(self.judgment_rules):
            if expr in text:
                return level, expr
        return 0, ""

    def check_ai_vocabulary(self, text: str) -> List[str]:
        """检测AI高频词汇"""
        found = []
        for word in self.ai_vocabulary:
            if word in text:
                found.append(word)
        return found

    def check_abstract_words(self, text: str) -> List[Tuple[str, str]]:
        """
        检测抽象词使用是否合规

        Returns:
            [(抽象词, 问题描述), ...]
        """
        issues = []
        for word, (use_when, avoid_when, must_follow) in self.abstract_word_rules.items():
            if word in text:
                # 检查后面是否有具体内容
                idx = text.find(word)
                after = text[idx + len(word):idx + len(word) + 50]
                if not re.search(r'\d|[a-zA-Z]|（|【|：', after):
                    issues.append((word, f"使用'{word}'后未跟随具体内容（{must_follow}）"))
        return issues

    def check_sentence_rhythm(self, text: str) -> Tuple[bool, str]:
        """
        检查句式节奏

        Returns:
            (是否合格, 问题描述)
        """
        sentences = re.split(r'[。；！？]', text)
        sentences = [s.strip() for s in sentences if s.strip()]

        if len(sentences) < 3:
            return True, ""

        # 检查连续'要……要……要……'
        yao_count = sum(1 for s in sentences if s.startswith('要'))
        if yao_count >= 3:
            return False, f"连续{yao_count}个'要……'句式，建议变化表达方式"

        # 检查连续'不仅……而且……'
        not_only = len(re.findall(r'不仅.{0,20}而且', text))
        if not_only >= 2:
            return False, f"使用{not_only}次'不仅……而且……'，建议减少"

        # 检查句子长度是否过于一致
        lengths = [len(s) for s in sentences]
        if len(set(lengths)) == 1 and len(lengths) >= 3:
            return False, "连续句子长度完全相同，建议变化节奏"

        return True, ""

    def get_style_report(self, text: str) -> Dict:
        """
        生成完整风格检查报告

        Returns:
            检查结果字典
        """
        report = {
            "fact_density": self.check_fact_density(text),
            "judgment_level": self.check_judgment_strength(text),
            "ai_vocabulary": self.check_ai_vocabulary(text),
            "abstract_words": self.check_abstract_words(text),
            "sentence_rhythm": self.check_sentence_rhythm(text),
            "overall_score": 0,
        }

        # 计算总分（100分制）
        score = 100
        if not report["fact_density"][0]:
            score -= 20
        if report["ai_vocabulary"]:
            score -= min(15, len(report["ai_vocabulary"]) * 3)
        if report["abstract_words"]:
            score -= min(15, len(report["abstract_words"]) * 5)
        if not report["sentence_rhythm"][0]:
            score -= 10
        report["overall_score"] = max(0, score)

        return report

    def get_people_daily_patterns(self) -> List[Dict]:
        """获取人民日报风格结构模式"""
        return [
            {"name": n, "pattern": p, "suitable": s, "risk": r}
            for n, p, s, r in self.structure_patterns
        ]


# ============================================================
# 语言锤炼技巧（整合自 white-moonkui/government-doc-writing）
# ============================================================

# 公文高频动词库
VERB_LIBRARY = {
    "表要求": ["必须", "应当", "务必", "切实", "严格", "坚决", "大力"],
    "表推进": ["推进", "推动", "促进", "深化", "落实", "落地", "见效"],
    "表加强": ["加强", "强化", "增强", "加大", "提升", "提高"],
    "表确保": ["确保", "保证", "保障", "实现", "达到", "做到"],
    "表整改": ["整改", "纠治", "整治", "清理", "规范", "完善"],
}

# 八股病诊断清单
EIGHT_LEGGED_DISEASES = [
    {"name": "空话套话病", "symptom": "在……的正确领导下、在……的大力支持下频繁出现", "fix": "直接陈述事实，非必要不冠名感谢"},
    {"name": "概念堆砌病", "symptom": "一段话塞进五六个概念，每个都说不透", "fix": "一个观点说深说透，宁缺毋滥"},
    {"name": "数字迷魂病", "symptom": "滥用百分比、增长率，没有对比分析", "fix": "数字要说人话，配合趋势判断"},
    {"name": "长句绕口令病", "symptom": "一句话七八十个字，中间无数个的", "fix": "一句话不超过40字，多用句号断开"},
    {"name": "万能动词病", "symptom": "同一篇文章加强出现七八次", "fix": "变化用词，同一个意思换着表述"},
]

# 句式变换技巧
SENTENCE_TRANSFORM_TIPS = [
    "长句变短句：拆分为几个短句，每句表达一个意思",
    "被动变主动：被列为…… → 列入……",
    "否定变肯定：不能不考虑 → 必须考虑",
    "虚词换实词：进行了解 → 了解；予以落实 → 落实",
    "赘语删减：通过……的方式 → 通过……；围绕……这一主题 → 围绕……主题",
]

# 起承转合关键表述
TRANSITION_PHRASES = {
    "开头起势": ["近年来，……", "当前，……", "面对……新形势/新任务/新要求，……", "根据……部署，……", "为深入贯彻……，……"],
    "转承过渡": ["同时也要看到，……", "在肯定成绩的同时，……", "但也要清醒认识到，……", "值得一提的是，……"],
    "结尾收束": ["总之，……", "下一步，我们将……", "让我们更加紧密地团结在……周围，为……而努力奋斗！"],
}

# 公文用语四要四不要
LANGUAGE_PRINCIPLES = [
    ("要准确规范", "不要模糊歧义"),
    ("要简洁明了", "不要啰嗦堆砌"),
    ("要庄重得体", "不要轻浮随意"),
    ("要逻辑严谨", "不要矛盾跳跃"),
]
