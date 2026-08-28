"""
政治表述规范模块 — 基于资深笔杆子经验蒸馏
涵盖高频规范表述对照表、重大提法、时政术语、称呼规范、易错字词
来源：white-moonkui/government-doc-writing + 权威渠道整理
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class TermCorrection:
    """表述纠正项"""
    wrong: str
    correct: str
    note: str = ""


@dataclass
class MajorConcept:
    """重大提法"""
    name: str
    full_text: str
    note: str = ""


@dataclass
class CurrentTerm:
    """时政术语"""
    term: str
    usage: str
    note: str = ""


# ============================================================
# 一、高频规范表述对照表
# ============================================================
STANDARD_EXPRESSIONS: List[TermCorrection] = [
    TermCorrection("党史学习教育活动", "党史学习教育", "不加'活动'二字"),
    TermCorrection("筑牢中华民族共同体意识", "铸牢中华民族共同体意识", "'铸'非'筑'"),
    TermCorrection("一带一路战略", '"一带一路"倡议', "是'倡议'非'战略'，需加引号"),
    TermCorrection("中国优秀传统文化", "中华优秀传统文化", "'中华'非'中国'"),
    TermCorrection("社会主义主要矛盾", "社会主要矛盾", "不加'主义'"),
    TermCorrection("发展理念", "新发展理念", "必须带'新'"),
    TermCorrection("四个意识四个自信两个维护", '"四个意识""四个自信""两个维护"', "必须加引号"),
    TermCorrection("以习近平新时代中国特色社会主义思想为统领", "以习近平新时代中国特色社会主义思想为指导", "'指导'非'统领'"),
    TermCorrection("脱贫攻坚战取得决定性胜利", "脱贫攻坚战取得全面胜利", "'全面'非'决定性'"),
    TermCorrection("全面从严治党永远在路上", "全面从严治党永远在路上", "必须加'党的'"),
    TermCorrection("截止", "截至", "'截止'表停止，'截至'表截止到某时间"),
    TermCorrection("制订", "制定", "'制订'侧重过程，'制定'侧重确定方案"),
    TermCorrection("权利", "权力", "'权利'侧重利益，'权力'侧重强制力"),
    TermCorrection("急待", "亟待", "'亟待'强调严重性和紧迫性"),
    TermCorrection("决不", "绝不", "'决不'表决心，'绝不'表绝对不可能"),
    TermCorrection("记取", "汲取", "'记取'强调记住，'汲取'强调吸取养分"),
    TermCorrection("其它", "其他", "泛指统一用'其他'"),
    TermCorrection("粘帖", "粘贴", ""),
    TermCorrection("帐号", "账号", ""),
    TermCorrection("精减", "精简", ""),
    TermCorrection("零突破", "零的突破", "注意加'的'"),
    TermCorrection("爆发疫情", "暴发疫情", "疫情用'暴发'"),
    TermCorrection("爆发山洪", "暴发山洪", "山洪用'暴发'"),
    TermCorrection("练就", "炼就", "'炼就'含锤炼之意"),
    TermCorrection("缴纳党费", "交纳党费", "党费用'交纳'"),
    TermCorrection("交纳税款", "交纳税款", "税款用'缴纳'"),
]

# ============================================================
# 二、重大提法规范
# ============================================================
MAJOR_CONCEPTS: List[MajorConcept] = [
    MajorConcept(
        "两个确立",
        "党确立习近平同志党中央的核心、全党的核心地位，确立习近平新时代中国特色社会主义思想的指导地位",
        "党的十九届六中全会提出"
    ),
    MajorConcept(
        "两个维护",
        "坚决维护习近平总书记党中央的核心、全党的核心地位，坚决维护党中央权威和集中统一领导",
        ""
    ),
    MajorConcept(
        "四个意识",
        "政治意识、大局意识、核心意识、看齐意识",
        ""
    ),
    MajorConcept(
        "四个自信",
        "道路自信、理论自信、制度自信、文化自信",
        ""
    ),
    MajorConcept(
        "四个全面",
        "全面建设社会主义现代化国家、全面深化改革、全面依法治国、全面从严治党",
        "2020年十九大后更新为'全面建设社会主义现代化国家'"
    ),
    MajorConcept(
        "五位一体",
        "经济建设、政治建设、文化建设、社会建设、生态文明建设",
        ""
    ),
    MajorConcept(
        "新发展理念",
        "创新、协调、绿色、开放、共享",
        "必须带'新'字"
    ),
    MajorConcept(
        "中国式现代化",
        "中国共产党领导的社会主义现代化，既有各国现代化的共同特征，更有基于自己国情的中国特色",
        "党的二十大核心命题"
    ),
    MajorConcept(
        "高质量发展",
        "全面建设社会主义现代化国家的首要任务",
        "已取代'高速增长'"
    ),
    MajorConcept(
        "新质生产力",
        "创新起主导作用，摆脱传统经济增长方式、生产力发展路径，具有高科技、高效能、高质量特征",
        "总书记2023年首次提出"
    ),
]

# ============================================================
# 三、2025-2026 高频时政术语
# ============================================================
CURRENT_TERMS: List[CurrentTerm] = [
    CurrentTerm("新质生产力", "加快发展新质生产力", "与'新型工业化''现代化产业体系'联动使用"),
    CurrentTerm("高质量发展", "高质量发展是首要任务", "已取代'高速增长'"),
    CurrentTerm("中国式现代化", "中国式现代化的……实践/探索/路径", "二十大核心命题"),
    CurrentTerm("党纪学习教育", "巩固拓展党纪学习教育成果", "2024年4-7月全党开展"),
    CurrentTerm("新时代党的建设新的伟大工程", "注意'新的伟大工程'是固定搭配", "不能省略'新的'"),
    CurrentTerm("网络强国", "以网络强国建设新成效为全面建设社会主义现代化国家作出新贡献", "2025年进一步强调"),
    CurrentTerm("数字中国", "加快建设网络强国、数字中国", "常与'网络强国'并列"),
    CurrentTerm("人工智能+", "开展'人工智能+'行动", "2025年政府工作报告首次提出"),
    CurrentTerm("低空经济", "多地写入政府工作报告", "2024-2025年热词"),
    CurrentTerm("银发经济", "应对人口老龄化的产业政策方向", ""),
    CurrentTerm("全过程人民民主", "全过程人民民主是社会主义民主政治的本质属性", "替代'人民民主'的更完整表述"),
    CurrentTerm("枫桥经验", "坚持和发展新时代'枫桥经验'", "基层治理经典表述"),
    CurrentTerm("浦江经验", "践行'浦江经验'，深入基层破解难题", "与枫桥经验并列"),
    CurrentTerm("四下基层", "宣传党的路线方针政策下基层、调查研究下基层、信访接待下基层、现场办公下基层", ""),
    CurrentTerm("千万工程", "'千村示范、万村整治'工程", "2025年持续深化"),
    CurrentTerm("乡村振兴", "深入推进乡村振兴", "注意阶段表述变化"),
    CurrentTerm("双碳", "积极稳妥推进碳达峰碳中和", "不提'率先'等激进表述"),
    CurrentTerm("新型举国体制", "健全新型举国体制，提升国家创新体系整体效能", "科技领域核心制度安排"),
]

# ============================================================
# 四、称呼规范
# ============================================================
ADDRESS_NORMS: List[TermCorrection] = [
    TermCorrection("党委政府", "党委和政府", "党委、政府并列时党委在前，加'和'"),
    TermCorrection("习近平主席", "习近平总书记", "党内场合用'总书记'，国家场合用'主席'"),
    TermCorrection("港澳台", "香港、澳门、台湾", "正式表述用全称"),
]

# ============================================================
# 五、表述规范通用原则
# ============================================================
GENERAL_PRINCIPLES: List[str] = [
    "用全称、不用简称（首次出现时）：'习近平新时代中国特色社会主义思想'不能简写",
    "注意时态变化：随会议召开更新表述，如'党的二十大及二十届二中、三中全会以来'",
    "慎用'最'字：除中央文件原文外，不自行添加'最核心''最根本''最关键'",
    "'进一步''持续''深入'等程度词非必要时不用，用则有实质内容支撑",
    "'着力''大力''全力'的选择要匹配实际情况：常规工作用'着力'，攻坚任务用'全力'",
    "年份用全称'2025年'，不写'25年'或\"'25年\"",
]

# ============================================================
# 六、标点符号常见错误
# ============================================================
PUNCTUATION_ERRORS: List[Tuple[str, str]] = [
    ("多层书名号混用", "书名号内再用书名号用单书名号（《……〈……〉……》）"),
    ("顿号逗号分号层次不清", "第一层用逗号，第二层用顿号，并列分句用分号"),
    ("引文末句号位置错误", "完整引文句号在引号内；不完整引文在引号外"),
    ("括注末尾标点错误", "句内括号末尾不用标点；句外括号末尾可用"),
    ("连接号混用", "半字线(-)用于复合词、全字线(—)用于时间起止、波浪线(～)用于数值范围"),
]

# ============================================================
# 七、逻辑错误警示
# ============================================================
LOGIC_ERRORS: List[str] = [
    "概念混淆：如'党委会'与'董事会'、'执行'与'落实'不加区分",
    "自相矛盾：如'原则上'与'一律'同时出现",
    "以偏概全：用个别案例推出全局结论",
    "因果倒置：把相关性当成因果性",
    "层级混乱：一级标题包含二级标题的内容",
]


class PoliticalTermChecker:
    """政治表述规范检查器"""

    def __init__(self):
        self.corrections = {c.wrong: c for c in STANDARD_EXPRESSIONS}
        self.address_norms = {a.wrong: a for a in ADDRESS_NORMS}

    def check(self, text: str) -> List[Dict]:
        """检查文本中的政治表述问题"""
        issues = []
        for wrong, correction in self.corrections.items():
            if wrong in text:
                issues.append({
                    "type": "political_expression",
                    "severity": "high",
                    "wrong": wrong,
                    "correct": correction.correct,
                    "note": correction.note,
                    "position": text.find(wrong),
                })
        for wrong, norm in self.address_norms.items():
            if wrong in text:
                issues.append({
                    "type": "address_norm",
                    "severity": "medium",
                    "wrong": wrong,
                    "correct": norm.correct,
                    "note": norm.note,
                    "position": text.find(wrong),
                })
        return issues

    def auto_correct(self, text: str) -> Tuple[str, List[Dict]]:
        """自动纠正政治表述"""
        corrected = text
        changes = []
        for wrong, correction in self.corrections.items():
            if wrong in corrected:
                corrected = corrected.replace(wrong, correction.correct)
                changes.append({
                    "wrong": wrong,
                    "correct": correction.correct,
                })
        for wrong, norm in self.address_norms.items():
            if wrong in corrected:
                corrected = corrected.replace(wrong, norm.correct)
                changes.append({
                    "wrong": wrong,
                    "correct": norm.correct,
                })
        return corrected, changes

    def get_major_concept(self, name: str) -> Optional[MajorConcept]:
        """获取重大提法全文"""
        for concept in MAJOR_CONCEPTS:
            if name in concept.name or concept.name in name:
                return concept
        return None

    def list_current_terms(self) -> List[Dict]:
        """列出当前时政术语"""
        return [{"term": t.term, "usage": t.usage, "note": t.note} for t in CURRENT_TERMS]


# 便捷函数
def check_political_terms(text: str) -> List[Dict]:
    """检查政治表述"""
    return PoliticalTermChecker().check(text)


def auto_correct_political_terms(text: str) -> Tuple[str, List[Dict]]:
    """自动纠正政治表述"""
    return PoliticalTermChecker().auto_correct(text)
