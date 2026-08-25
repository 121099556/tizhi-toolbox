"""
文档解析器
识别公文文档中每个段落的角色（标题、正文、各级标题、附件、落款等）
整合自 gongwen-format-skill + gongwen-skill 的段落识别逻辑
"""

import re
from enum import Enum
from dataclasses import dataclass
from typing import List, Optional, Dict, Tuple


class ParagraphRole(str, Enum):
    """段落角色枚举"""
    TITLE = "title"           # 标题/单位抬头
    SALUTATION = "salutation" # 称谓
    H1 = "h1"                 # 一级标题「一、」
    H2 = "h2"                 # 二级标题「（一）」
    H3 = "h3"                 # 三级标题「1.」
    H4 = "h4"                 # 四级标题「（1）」
    BODY = "body"             # 正文
    ATTACHMENT = "attachment" # 附件说明
    SIGN_UNIT = "sign_unit"   # 落款单位
    SIGN_DATE = "sign_date"   # 落款日期
    EMPTY = "empty"           # 空行


ROLE_CN = {
    ParagraphRole.TITLE: "标题",
    ParagraphRole.SALUTATION: "称谓",
    ParagraphRole.H1: "一级标题",
    ParagraphRole.H2: "二级标题",
    ParagraphRole.H3: "三级标题",
    ParagraphRole.H4: "四级标题",
    ParagraphRole.BODY: "正文",
    ParagraphRole.ATTACHMENT: "附件",
    ParagraphRole.SIGN_UNIT: "落款单位",
    ParagraphRole.SIGN_DATE: "落款日期",
    ParagraphRole.EMPTY: "空行",
}


# ---- 正则表达式规则 ----
RE_H1 = re.compile(r'^\s*[一二三四五六七八九十]+[、.．]')
RE_H2CN = re.compile(r'^\s*[（(]\s*[一二三四五六七八九十]+\s*[）)]')
RE_H2NUM = re.compile(r'^\s*\d+\.\d+(?=[ \t　、．.）)]|$)')
RE_H2CAP = re.compile(r'^\s*(\d+)\.(\d+)[ \t　、．.]*\s*(.*)$', re.S)
RE_H2 = re.compile(
    r'^\s*(?:[（(]\s*[一二三四五六七八九十]+\s*[）)]'
    r'|\d+\.\d+(?=[ \t　、．.）)]|$))'
)
RE_L3 = re.compile(r'^\s*\d+\s*[、.．](?!\d)')
RE_L4 = re.compile(r'^\s*[（(]\s*(\d+)\s*[）)]\s*(.*)$', re.S)
RE_TITLE = re.compile(
    r'关于.{0,80}的.{0,40}'
    r'(报告|汇报|通知|请示|意见|方案|总结|计划|纪要|函|批复|决定|通报|公告|说明|情况)'
)
RE_DATE = re.compile(
    r'^[\s\d〇○零一二三四五六七八九十廿卅×*]{2,14}年'
    r'[\s\d〇○零一二三四五六七八九十廿卅×*]{1,5}月'
    r'[\s\d〇○零一二三四五六七八九十廿卅×*]{1,5}日\s*$'
)
RE_ATTACH = re.compile(r'^\s*附\s*件\s*\d*\s*[:：]?')


@dataclass
class ParseResult:
    """解析结果"""
    roles: List[ParagraphRole]
    texts: List[str]
    title_indices: List[int]
    sign_date_index: Optional[int]
    sign_unit_index: Optional[int]
    table_count: int

    def get_role_texts(self, role: ParagraphRole) -> List[Tuple[int, str]]:
        """获取指定角色的所有段落（索引, 文本）"""
        return [(i, t) for i, (r, t) in enumerate(zip(self.roles, self.texts)) if r == role]

    def summary(self) -> Dict[str, int]:
        """统计各角色段落数量"""
        counts = {}
        for r in self.roles:
            if r != ParagraphRole.EMPTY:
                counts[r.value] = counts.get(r.value, 0) + 1
        return counts


class DocumentParser:
    """
    公文文档解析器
    识别文档中每个段落的角色，为后续格式化和检查提供基础
    """

    def __init__(self, title_lines: Optional[int] = None):
        """
        Args:
            title_lines: 强制把开头N个非空段落识别为标题区（自动识别不准时用）
        """
        self.title_lines = title_lines

    @staticmethod
    def is_salutation(text: str) -> bool:
        """判断是否为称谓行：短且以冒号结尾，如「各位领导：」"""
        return 0 < len(text) <= 14 and text.endswith(('：', ':'))

    def classify(self, texts: List[str]) -> List[ParagraphRole]:
        """
        根据段落文字判断每段的角色

        Args:
            texts: 段落文本列表

        Returns:
            与texts等长的角色列表
        """
        n = len(texts)
        roles = [ParagraphRole.EMPTY] * n
        nonempty = [i for i in range(n) if texts[i]]
        if not nonempty:
            return roles

        # ---- 标题区 ----
        title_idxs = self._identify_title(texts, nonempty)
        for i in title_idxs:
            roles[i] = ParagraphRole.TITLE
        last_title = max(title_idxs) if title_idxs else -1

        # ---- 落款（单位 + 日期）----
        sign_date_idx, sign_unit_idx = self._identify_signature(texts, nonempty, last_title)
        if sign_date_idx is not None:
            roles[sign_date_idx] = ParagraphRole.SIGN_DATE
        if sign_unit_idx is not None:
            roles[sign_unit_idx] = ParagraphRole.SIGN_UNIT

        # ---- 称谓（标题之后第一段）----
        after = [i for i in nonempty if i > last_title]
        if after and roles[after[0]] == ParagraphRole.EMPTY and self.is_salutation(texts[after[0]]):
            roles[after[0]] = ParagraphRole.SALUTATION

        # ---- 其余段落 ----
        for i in range(n):
            if roles[i] != ParagraphRole.EMPTY:
                continue
            t = texts[i]
            if not t:
                roles[i] = ParagraphRole.EMPTY
            elif RE_H1.match(t):
                roles[i] = ParagraphRole.H1
            elif RE_H2.match(t):
                roles[i] = ParagraphRole.H2
            elif RE_L3.match(t):
                roles[i] = ParagraphRole.H3
            elif RE_L4.match(t):
                roles[i] = ParagraphRole.H4
            elif RE_ATTACH.match(t):
                roles[i] = ParagraphRole.ATTACHMENT
            else:
                roles[i] = ParagraphRole.BODY

        return roles

    def _identify_title(self, texts: List[str], nonempty: List[int]) -> List[int]:
        """识别标题区"""
        if self.title_lines and self.title_lines > 0:
            return nonempty[:self.title_lines]

        title_idxs = []
        for i in nonempty:
            t = texts[i]
            if RE_TITLE.search(t):
                title_idxs.append(i)
                break
            if RE_H1.match(t) or RE_H2.match(t) or RE_ATTACH.match(t) or self.is_salutation(t):
                break
            if len(t) > 45:
                if not title_idxs:
                    title_idxs.append(i)
                break
            title_idxs.append(i)
            if len(title_idxs) >= 3:
                break

        if not title_idxs:
            title_idxs = [nonempty[0]]
        return title_idxs

    def _identify_signature(
        self, texts: List[str], nonempty: List[int], last_title: int
    ) -> Tuple[Optional[int], Optional[int]]:
        """识别落款区（日期 + 单位）"""
        sign_date_idx = None
        for i in reversed(nonempty):
            if i <= last_title:
                break
            if RE_DATE.match(texts[i]):
                sign_date_idx = i
                break

        sign_unit_idx = None
        if sign_date_idx is not None:
            candidates = [j for j in nonempty if last_title < j < sign_date_idx]
            for i in reversed(candidates):
                if (len(texts[i]) <= 25
                        and not RE_H1.match(texts[i])
                        and not RE_H2.match(texts[i])):
                    sign_unit_idx = i
                    break

        return sign_date_idx, sign_unit_idx

    def parse(self, texts: List[str], table_count: int = 0) -> ParseResult:
        """
        完整解析文档

        Args:
            texts: 段落文本列表
            table_count: 文档中表格数量

        Returns:
            ParseResult 解析结果
        """
        roles = self.classify(texts)
        title_indices = [i for i, r in enumerate(roles) if r == ParagraphRole.TITLE]
        sign_date_idx = next((i for i, r in enumerate(roles) if r == ParagraphRole.SIGN_DATE), None)
        sign_unit_idx = next((i for i, r in enumerate(roles) if r == ParagraphRole.SIGN_UNIT), None)

        return ParseResult(
            roles=roles,
            texts=texts,
            title_indices=title_indices,
            sign_date_index=sign_date_idx,
            sign_unit_index=sign_unit_idx,
            table_count=table_count,
        )

    @staticmethod
    def cn_num(n: int) -> str:
        """阿拉伯数字转公文中文序号：1→一、10→十、11→十一"""
        digits = '〇一二三四五六七八九'
        if n <= 0:
            return str(n)
        if n < 10:
            return digits[n]
        if n == 10:
            return '十'
        if n < 20:
            return '十' + digits[n % 10]
        if n < 100:
            t, o = divmod(n, 10)
            return digits[t] + '十' + (digits[o] if o else '')
        return str(n)
