"""
去AI味模块
检测并修复24种AI写作痕迹，注入真实个性和具体细节
来源：Humanizer-zh + official-document-skill
"""

import re
from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional


@dataclass
class AIPattern:
    """AI写作模式"""
    code: str
    name: str
    category: str          # 内容模式/语言语法/风格/交流/填充
    description: str
    keywords: List[str]
    fix_method: str


class AIPatternDetector:
    """AI写作模式检测器"""

    PATTERNS = [
        AIPattern("inflated_significance", "过度强调意义", "内容模式",
                  "通过添加关于任意方面如何代表或促进更广泛主题的陈述来夸大重要性",
                  ["标志着", "见证了", "是……的体现", "至关重要", "凸显", "彰显", "反映了更广泛的",
                   "象征着", "为……奠定基础", "关键转折点", "不可磨灭的印记", "深深植根于"],
                  "直接陈述事实，删除意义拔高"),
        AIPattern("promotional_language", "宣传广告式语言", "内容模式",
                  "使用夸张的宣传性语言，无法保持中立",
                  ["充满活力的", "丰富的", "深刻的", "开创性的", "著名的", "令人叹为观止的",
                   "必游之地", "迷人的", "坐落于", "位于……的中心", "致力于", "自然之美"],
                  "使用客观描述，删除夸张修饰"),
        AIPattern("superficial_ing", "肤浅的-ing分析", "内容模式",
                  "在句子末尾添加现在分词短语增加虚假深度",
                  ["突出", "确保", "反映", "象征", "为……做出贡献", "培养", "涵盖", "展示"],
                  "删除-ing结尾短语，或改为独立句子"),
        AIPattern("vague_attribution", "模糊归因", "内容模式",
                  "将观点归因于模糊的权威而不提供具体来源",
                  ["行业报告显示", "观察者指出", "专家认为", "一些批评者认为", "多个来源"],
                  "提供具体来源名称和时间"),
        AIPattern("formulaic_challenges", "公式化挑战部分", "内容模式",
                  "包含公式化的'挑战与未来展望'部分",
                  ["尽管其……面临若干挑战", "尽管存在这些挑战", "挑战与遗产", "未来展望"],
                  "删除公式化部分，或用具体问题替代"),
        AIPattern("ai_vocabulary", "AI高频词汇", "语言语法",
                  "2023年后文本中高频出现的词汇",
                  ["此外", "至关重要", "深入探讨", "强调", "持久的", "增强", "培养", "获得",
                   "突出", "相互作用", "复杂", "关键", "格局", "展示", "宝贵的", "充满活力的"],
                  "用更具体的词汇替代或删除"),
        AIPattern("copula_avoidance", "系动词回避", "语言语法",
                  "用复杂结构替代简单的系动词'是'",
                  ["作为", "代表", "标志着", "充当", "拥有", "设有", "提供"],
                  "直接使用'是'/'有'"),
        AIPattern("negative_parallelism", "否定式排比", "语言语法",
                  "'不仅……而且……'等结构过度使用",
                  ["不仅", "而且", "这不仅仅是", "而是"],
                  "直接陈述，删除排比结构"),
        AIPattern("rule_of_three", "三段式法则", "语言语法",
                  "强行将想法分成三组以显得全面",
                  [],
                  "改为两项或四项，或用段落表达"),
        AIPattern("synonym_cycling", "刻意换词", "语言语法",
                  "过度使用同义词替换避免重复",
                  [],
                  "统一使用同一词汇，允许合理重复"),
        AIPattern("false_range", "虚假范围", "语言语法",
                  "使用'从X到Y'结构但X和Y不在有意义尺度上",
                  ["从", "到"],
                  "直接列举内容，删除范围结构"),
        AIPattern("em_dash_overuse", "破折号过度使用", "风格",
                  "破折号使用频率高于人类写作",
                  ["—", "——"],
                  "用逗号或句号替代破折号"),
        AIPattern("bold_overuse", "粗体过度使用", "风格",
                  "机械地用粗体强调短语",
                  [],
                  "减少粗体使用，仅在关键术语处使用"),
        AIPattern("inline_heading_lists", "内联标题列表", "风格",
                  "列表项以粗体标题开头后跟冒号",
                  [],
                  "改为段落或普通列表"),
        AIPattern("emoji_overuse", "表情符号过度使用", "风格",
                  "用表情符号装饰标题或项目符号",
                  [],
                  "公文中不使用表情符号"),
        AIPattern("chatbot_artifacts", "聊天机器人痕迹", "交流",
                  "作为聊天机器人对话的文本被粘贴为内容",
                  ["希望这对您有帮助", "当然", "一定", "您说得完全正确", "请告诉我",
                   "这是一个", "下面是", "如需我继续"],
                  "删除所有聊天机器人式表达"),
        AIPattern("knowledge_cutoff", "知识截止免责声明", "交流",
                  "关于信息不完整的AI免责声明留在文本中",
                  ["截至", "根据我最后的训练", "虽然具体细节有限", "基于可用信息"],
                  "删除免责声明，直接陈述已知信息"),
        AIPattern("sycophantic_tone", "谄媚语气", "交流",
                  "过于积极、讨好的语言",
                  ["好问题", "您说得完全正确", "这是一个很好的观点"],
                  "使用客观中立的回应"),
        AIPattern("filler_phrases", "填充短语", "填充",
                  "无意义的填充性表达",
                  ["为了实现这一目标", "由于……的事实", "在这个时间点", "在您需要帮助的情况下",
                   "系统具有处理的能力", "值得注意的是"],
                  "用简洁表达替代"),
        AIPattern("over_qualification", "过度限定", "填充",
                  "过度限定陈述",
                  ["可以潜在地可能", "可能会有一些", "或许可能"],
                  "直接陈述，减少限定词"),
        AIPattern("generic_positive", "通用积极结论", "填充",
                  "模糊的乐观结尾",
                  ["未来看起来光明", "激动人心的时代即将到来", "代表了向正确方向迈出的重要一步"],
                  "用具体的下一步计划替代"),
    ]

    def __init__(self):
        self.patterns = {p.code: p for p in self.PATTERNS}

    def detect(self, text: str) -> List[Tuple[AIPattern, List[str]]]:
        """
        检测文本中的AI写作模式

        Returns:
            [(模式, 匹配到的关键词列表), ...]
        """
        results = []
        for pattern in self.PATTERNS:
            matched = []
            for keyword in pattern.keywords:
                if keyword and keyword in text:
                    matched.append(keyword)
            if matched or pattern.code in ("rule_of_three", "synonym_cycling", "bold_overuse",
                                            "inline_heading_lists", "emoji_overuse"):
                # 对无关键词的模式做特殊检测
                if pattern.code == "rule_of_three":
                    if self._detect_rule_of_three(text):
                        results.append((pattern, ["三段式结构"]))
                elif pattern.code == "em_dash_overuse":
                    count = text.count("—") + text.count("——")
                    if count >= 3:
                        results.append((pattern, [f"破折号{count}处"]))
                elif matched:
                    results.append((pattern, matched))
        return results

    def _detect_rule_of_three(self, text: str) -> bool:
        """检测三段式结构"""
        # 检测连续三个并列短语
        sentences = re.split(r'[，。；]', text)
        for s in sentences:
            parts = re.split(r'[、，]', s)
            if len(parts) == 3 and all(len(p.strip()) > 2 for p in parts):
                # 检查是否是形容词并列
                if all(not re.search(r'\d|动词|名词', p) for p in parts):
                    return True
        return False

    def get_pattern_categories(self) -> Dict[str, List[AIPattern]]:
        """按类别获取模式"""
        categories = {}
        for p in self.PATTERNS:
            categories.setdefault(p.category, []).append(p)
        return categories


class Humanizer:
    """
    去AI味处理器
    检测AI写作痕迹并提供修复建议
    """

    def __init__(self):
        self.detector = AIPatternDetector()

    def analyze(self, text: str) -> Dict:
        """
        分析文本的AI痕迹

        Returns:
            分析结果字典
        """
        patterns = self.detector.detect(text)

        # 计算各维度评分（1-10分，越高越人性化）
        scores = {
            "directness": self._score_directness(text),
            "rhythm": self._score_rhythm(text),
            "trust": self._score_trust(text),
            "authenticity": self._score_authenticity(text, patterns),
            "conciseness": self._score_conciseness(text),
        }
        total = sum(scores.values())

        return {
            "patterns_found": [(p.code, p.name, matches) for p, matches in patterns],
            "pattern_count": len(patterns),
            "scores": scores,
            "total_score": total,
            "max_score": 50,
            "level": self._get_level(total),
        }

    def _score_directness(self, text: str) -> int:
        """直接性评分"""
        score = 10
        filler = ["为了实现", "由于", "在这个时间点", "值得注意的是", "此外", "然而"]
        for f in filler:
            if f in text:
                score -= 1
        return max(1, score)

    def _score_rhythm(self, text: str) -> int:
        """节奏评分"""
        sentences = re.split(r'[。！？]', text)
        sentences = [s for s in sentences if s.strip()]
        if len(sentences) < 2:
            return 7
        lengths = [len(s) for s in sentences]
        if len(set(lengths)) == 1:
            return 3
        if max(lengths) - min(lengths) > 20:
            return 9
        return 7

    def _score_trust(self, text: str) -> int:
        """信任度评分"""
        score = 10
        over_explain = ["也就是说", "换句话说", "需要注意的是", "值得一提的是"]
        for e in over_explain:
            if e in text:
                score -= 2
        return max(1, score)

    def _score_authenticity(self, text: str, patterns) -> int:
        """真实性评分"""
        score = 10 - len(patterns)
        return max(1, min(10, score))

    def _score_conciseness(self, text: str) -> int:
        """精炼度评分"""
        score = 10
        # 检查冗余表达
        redundant = ["的的", "了了", "进行了进行", "可以能够", "可能或许"]
        for r in redundant:
            if r in text:
                score -= 2
        return max(1, score)

    def _get_level(self, score: int) -> str:
        """根据总分获取等级"""
        if score >= 45:
            return "优秀，已去除AI痕迹"
        elif score >= 35:
            return "良好，仍有改进空间"
        else:
            return "需要重新修订"

    def suggest_fixes(self, text: str) -> List[Dict]:
        """
        生成修复建议

        Returns:
            [{"pattern": 模式名, "issue": 问题, "suggestion": 建议}, ...]
        """
        patterns = self.detector.detect(text)
        suggestions = []
        for pattern, matches in patterns:
            suggestions.append({
                "pattern": pattern.name,
                "category": pattern.category,
                "matched": matches,
                "issue": pattern.description,
                "suggestion": pattern.fix_method,
            })
        return suggestions

    def humanize(self, text: str) -> Tuple[str, Dict]:
        """
        执行去AI味处理（提供修改后的文本和分析报告）

        注意：本方法执行基础的自动修复，复杂改写建议人工介入

        Returns:
            (修改后的文本, 分析报告)
        """
        report = self.analyze(text)
        result = text

        # 基础自动修复
        # 1. 删除聊天机器人痕迹
        chatbot_phrases = [
            "希望这对您有帮助！", "希望这对您有帮助。", "当然可以！", "当然可以。",
            "下面是", "以下是", "如需我继续", "请告诉我",
        ]
        for phrase in chatbot_phrases:
            result = result.replace(phrase, "")

        # 2. 替换填充短语
        filler_map = {
            "为了实现这一目标": "为此",
            "由于下雨的事实": "因为下雨",
            "在这个时间点": "现在",
            "值得注意的是": "",
            "此外，": "",
        }
        for old, new in filler_map.items():
            result = result.replace(old, new)

        # 3. 减少破折号
        result = re.sub(r'——+', '，', result)

        return result.strip(), report
