"""
公文格式化引擎
将 Word 文档排版为 GB/T 9704-2012 标准格式
整合自 gongwen-format-skill + format-xingwen-word + gongwen-skill 的格式化逻辑
"""

import re
from typing import List, Dict, Optional, Tuple

try:
    from docx import Document
    from docx.shared import Pt, Cm, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
except ImportError:
    Document = None

from .parser import DocumentParser, ParagraphRole, ParseResult, RE_H2CAP, RE_L3, RE_L4
from .font_utils import FontManager, set_run_fonts, has_ambiguous_cjk


# 格式规格常量（GB/T 9704-2012）
DEFAULT_SPEC = {
    "page_width_cm": 21.0,
    "page_height_cm": 29.7,
    "margin_top_cm": 3.7,
    "margin_bottom_cm": 3.5,
    "margin_left_cm": 2.8,
    "margin_right_cm": 2.6,
    "line_spacing_mult": 1.25,
    "line_base_pt": 24,
    "first_line_indent_chars": 2,
    "h1_before_lines": 1.0,
    "h2_before_lines": 0.5,
    "title_after_lines": 1.5,
    "table_before_lines": 0.5,
}


class DocumentFormatter:
    """
    公文格式化引擎
    将已有 Word 文档排版为标准公文格式
    """

    def __init__(self, spec: Optional[dict] = None, font_manager: Optional[FontManager] = None):
        """
        Args:
            spec: 格式规格字典，覆盖默认值
            font_manager: 字体管理器
        """
        self.spec = {**DEFAULT_SPEC, **(spec or {})}
        self.font_manager = font_manager or FontManager()

    # ---- 基础格式设置 ----

    def set_run(self, run, font_name: str, size_pt: float, color: bool = True):
        """
        统一一个文字 run 的字体、字号，清除多余颜色/加粗

        Args:
            run: docx Run 对象
            font_name: 中文字体名
            size_pt: 字号（磅）
            color: 是否统一为黑色
        """
        run.font.size = Pt(size_pt)
        run.font.bold = False
        if color:
            run.font.color.rgb = RGBColor(0, 0, 0)

        rpr = run._r.get_or_add_rPr()
        rfonts = rpr.find(qn('w:rFonts'))
        if rfonts is None:
            rfonts = OxmlElement('w:rFonts')
            rpr.insert(0, rfonts)
        set_run_fonts(rfonts, font_name, run.text, self.font_manager.western_font)

    def set_run_font_only(self, run, font_name: str):
        """仅统一字体（用于表格单元格，保留原字号/加粗）"""
        run.font.color.rgb = RGBColor(0, 0, 0)
        rpr = run._r.get_or_add_rPr()
        rfonts = rpr.find(qn('w:rFonts'))
        if rfonts is None:
            rfonts = OxmlElement('w:rFonts')
            rpr.insert(0, rfonts)
        set_run_fonts(rfonts, font_name, run.text, self.font_manager.western_font)

    def set_line_spacing(self, p, mult: Optional[float] = None, pt: Optional[float] = None,
                          before_lines: float = 0, after_lines: float = 0):
        """
        设置行距和段前段后

        Args:
            p: docx Paragraph 对象
            mult: 倍数行距（如1.25）
            pt: 固定行距（磅）
            before_lines: 段前行数
            after_lines: 段后行数
        """
        pPr = p._p.get_or_add_pPr()
        spacing = pPr.find(qn('w:spacing'))
        if spacing is None:
            spacing = OxmlElement('w:spacing')
            pPr.append(spacing)

        if mult:
            spacing.set(qn('w:line'), str(int(240 * mult)))
            spacing.set(qn('w:lineRule'), 'auto')
        elif pt:
            spacing.set(qn('w:line'), str(int(pt * 20)))
            spacing.set(qn('w:lineRule'), 'exact')

        for a in ('w:beforeAutospacing', 'w:afterAutospacing'):
            if spacing.get(qn(a)) is not None:
                del spacing.attrib[qn(a)]

        base_pt = pt if pt else self.spec["line_base_pt"]
        self._set_before(spacing, base_pt, before_lines)
        self._set_after(spacing, base_pt, after_lines)

    def _set_before(self, spacing, pt: float, before_lines: float):
        if before_lines:
            spacing.set(qn('w:beforeLines'), str(int(before_lines * 100)))
            spacing.set(qn('w:before'), str(int(pt * 20 * before_lines)))
        else:
            spacing.set(qn('w:before'), '0')
            if spacing.get(qn('w:beforeLines')) is not None:
                del spacing.attrib[qn('w:beforeLines')]

    def _set_after(self, spacing, pt: float, after_lines: float):
        if after_lines:
            spacing.set(qn('w:afterLines'), str(int(after_lines * 100)))
            spacing.set(qn('w:after'), str(int(pt * 20 * after_lines)))
        else:
            spacing.set(qn('w:after'), '0')
            if spacing.get(qn('w:afterLines')) is not None:
                del spacing.attrib[qn('w:afterLines')]

    def set_first_line_indent(self, p, chars: float):
        """首行缩进 chars 字符（chars=0 表示顶格）"""
        pPr = p._p.get_or_add_pPr()
        ind = pPr.find(qn('w:ind'))
        if ind is None:
            ind = OxmlElement('w:ind')
            pPr.append(ind)

        for a in ('w:firstLine', 'w:firstLineChars', 'w:hanging', 'w:hangingChars',
                  'w:left', 'w:leftChars', 'w:start', 'w:startChars'):
            if ind.get(qn(a)) is not None:
                del ind.attrib[qn(a)]

        if chars:
            body_size = self.font_manager.get_font_for_role("body")[1]
            ind.set(qn('w:firstLineChars'), str(int(chars * 100)))
            ind.set(qn('w:firstLine'), str(int(chars * body_size * 20)))

    # ---- 页面设置 ----

    def set_page_setup(self, doc):
        """设置页面大小和页边距"""
        for section in doc.sections:
            section.page_width = Cm(self.spec["page_width_cm"])
            section.page_height = Cm(self.spec["page_height_cm"])
            section.top_margin = Cm(self.spec["margin_top_cm"])
            section.bottom_margin = Cm(self.spec["margin_bottom_cm"])
            section.left_margin = Cm(self.spec["margin_left_cm"])
            section.right_margin = Cm(self.spec["margin_right_cm"])

    # ---- 表格处理 ----

    def apply_table_spacing(self, doc):
        """表格整体段前N行：落在表格上方相邻段落的段后"""
        body = doc.element.body
        n = 0
        for tbl in body.findall(qn('w:tbl')):
            prev = tbl.getprevious()
            if prev is not None and prev.tag == qn('w:p'):
                self._set_para_after(prev, self.spec["line_base_pt"], self.spec["table_before_lines"])
                n += 1
        return n

    def _set_para_after(self, p_element, pt: float, after_lines: float):
        pPr = p_element.find(qn('w:pPr'))
        if pPr is None:
            pPr = OxmlElement('w:pPr')
            p_element.insert(0, pPr)
        spacing = pPr.find(qn('w:spacing'))
        if spacing is None:
            spacing = OxmlElement('w:spacing')
            pPr.append(spacing)
        if spacing.get(qn('w:afterAutospacing')) is not None:
            del spacing.attrib[qn('w:afterAutospacing')]
        self._set_after(spacing, pt, after_lines)

    def format_tables(self, doc):
        """格式化表格：整体居中，统一字体"""
        for table in doc.tables:
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            for row in table.rows:
                for cell in row.cells:
                    for p in cell.paragraphs:
                        for run in p.runs:
                            self.set_run_font_only(run, self.font_manager.get_font_for_role("body")[0])

    # ---- 编号规范化 ----

    def plan_numbering(self, roles: List[ParagraphRole], texts: List[str]) -> Dict[int, str]:
        """
        规划二级标题编号规范化：数字分级「1.1」→ 公文括号序号「（一）」
        返回 {段索引: 新文字}
        """
        plan = {}
        for i, t in enumerate(texts):
            if roles[i] != ParagraphRole.H2:
                continue
            # 已是「（一）」式的跳过
            if re.match(r'^\s*[（(]\s*[一二三四五六七八九十]+\s*[）)]', t):
                continue
            m = RE_H2CAP.match(t)
            if m:
                plan[i] = '（%s）%s' % (DocumentParser.cn_num(int(m.group(2))), m.group(3).strip())
        return plan

    def plan_l3_promotion(self, roles: List[ParagraphRole], texts: List[str]) -> Dict[int, str]:
        """
        三级优先：不允许跳过三级直接用四级
        若某节尚未出现「1.」却直接用「（1）」，提升为三级「1.」
        """
        plan = {}
        l3_seen = False
        for i, t in enumerate(texts):
            if roles[i] in (ParagraphRole.TITLE, ParagraphRole.H1, ParagraphRole.H2):
                l3_seen = False
                continue
            if roles[i] not in (ParagraphRole.BODY, ParagraphRole.H4) or not t:
                continue
            if RE_L3.match(t):
                l3_seen = True
                continue
            m = RE_L4.match(t)
            if m and not l3_seen:
                plan[i] = '%s.%s' % (m.group(1), m.group(2).strip())
        return plan

    @staticmethod
    def set_para_text(p, text: str):
        """把整段文字重写为text，保留首个run的格式"""
        if p.runs:
            p.runs[0].text = text
            for r in p.runs[1:]:
                r.text = ''
        else:
            p.add_run(text)

    # ---- 引号转换 ----

    def apply_quotes(self, doc):
        """全文（含表格）英文双引号 → 中文双引号"""
        for p in doc.paragraphs:
            self._convert_quotes_in_para(p)
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for p in cell.paragraphs:
                        self._convert_quotes_in_para(p)

    def _convert_quotes_in_para(self, p):
        opening = True
        for run in p.runs:
            if '"' not in run.text:
                continue
            out = []
            for ch in run.text:
                if ch == '"':
                    out.append('“' if opening else '”')
                    opening = not opening
                else:
                    out.append(ch)
            run.text = ''.join(out)

    # ---- 空格清理 ----

    RE_CJK_CH = re.compile(
        r'[\u2e80-\u303f\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff'
        r'\ufe30-\ufe4f\uff00-\uffef\u2014\u2018\u2019\u201c\u201d\u2026\u00b7]'
    )
    RE_GAP = re.compile(r'(\S)[ \t\u00a0\u2000-\u200a\u202f\u3000]+(\S)')
    _SPACE_CHARS = ' \t\u00a0\u3000\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u202f'

    def _gap_decide(self, m):
        L, R = m.group(1), m.group(2)
        if self.RE_CJK_CH.match(L) or self.RE_CJK_CH.match(R):
            return L + R
        if L.isalnum() and R.isalnum():
            return m.group(0)
        if L.isdigit() or R.isdigit():
            return L + R
        return m.group(0)

    def clean_spaces_text(self, s: str) -> str:
        prev = None
        while prev != s:
            prev = s
            s = self.RE_GAP.sub(self._gap_decide, s)
        return s

    def apply_spaces(self, doc) -> int:
        """全文清理数字/英文两侧多余空格，返回删除的空格数"""
        removed = 0
        for p in doc.paragraphs:
            removed += self._clean_spaces_runs(p.runs)
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for p in cell.paragraphs:
                        removed += self._clean_spaces_runs(p.runs)
        return removed

    def _clean_spaces_runs(self, runs) -> int:
        texts = [r.text for r in runs]
        removed = 0
        for i, t in enumerate(texts):
            if not t:
                continue
            prev_ch = next_ch = ''
            for j in range(i - 1, -1, -1):
                st = texts[j].rstrip(self._SPACE_CHARS)
                if st:
                    prev_ch = st[-1]
                    break
            for j in range(i + 1, len(texts)):
                st = texts[j].lstrip(self._SPACE_CHARS)
                if st:
                    next_ch = st[0]
                    break
            padded = prev_ch + t + next_ch
            cleaned = self.clean_spaces_text(padded)
            if prev_ch:
                cleaned = cleaned[1:]
            if next_ch:
                cleaned = cleaned[:-1]
            if cleaned != t:
                removed += len(t) - len(cleaned)
                texts[i] = cleaned
        for r, t in zip(runs, texts):
            if r.text != t:
                r.text = t
        return removed

    # ---- 主格式化函数 ----

    def format_document(self, doc, parse_result: ParseResult) -> Dict[str, int]:
        """
        按角色把格式套到每个段落上

        Args:
            doc: python-docx Document 对象
            parse_result: 解析结果

        Returns:
            各角色段落数量统计
        """
        roles = parse_result.roles
        counts = {}

        for i, p in enumerate(doc.paragraphs):
            if i >= len(roles):
                break
            role = roles[i]
            role_key = role.value if hasattr(role, 'value') else str(role)
            counts[role_key] = counts.get(role_key, 0) + 1

            before = (self.spec["h1_before_lines"] if role == ParagraphRole.H1
                      else self.spec["h2_before_lines"] if role == ParagraphRole.H2
                      else 0)
            after = self.spec["title_after_lines"] if role == ParagraphRole.TITLE else 0

            self.set_line_spacing(p, mult=self.spec["line_spacing_mult"],
                                   before_lines=before, after_lines=after)

            if role == ParagraphRole.EMPTY:
                continue

            font_name, size = self.font_manager.get_font_for_role(role_key)
            for run in p.runs:
                self.set_run(run, font_name, size)

            if role == ParagraphRole.TITLE:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                self.set_first_line_indent(p, 0)
            elif role in (ParagraphRole.SIGN_UNIT, ParagraphRole.SIGN_DATE):
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                self.set_first_line_indent(p, 0)
            elif role in (ParagraphRole.SALUTATION, ParagraphRole.ATTACHMENT):
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                self.set_first_line_indent(p, 0)
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                self.set_first_line_indent(p, self.spec["first_line_indent_chars"])

        # 页面设置
        self.set_page_setup(doc)

        # 表格
        self.format_tables(doc)

        return counts

    def format(self, input_path: str, output_path: Optional[str] = None,
               title_lines: Optional[int] = None,
               fix_numbering: bool = True, fix_quotes: bool = True,
               fix_spaces: bool = True) -> Tuple[str, dict]:
        """
        完整格式化流程

        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径（None则自动生成）
            title_lines: 强制标题行数
            fix_numbering: 是否修正编号
            fix_quotes: 是否转换引号
            fix_spaces: 是否清理空格

        Returns:
            (输出文件路径, 处理报告)
        """
        import os

        doc = Document(input_path)
        texts = [p.text.strip() for p in doc.paragraphs]

        parser = DocumentParser(title_lines=title_lines)
        parse_result = parser.parse(texts, table_count=len(doc.tables))

        report = {
            "parse_summary": parse_result.summary(),
            "table_count": len(doc.tables),
            "numbering_fixes": 0,
            "l3_promotions": 0,
            "quotes_converted": 0,
            "spaces_removed": 0,
        }

        # 编号规范化
        if fix_numbering:
            num_plan = self.plan_numbering(parse_result.roles, texts)
            l3_plan = self.plan_l3_promotion(parse_result.roles, texts)
            for i, new_text in num_plan.items():
                self.set_para_text(doc.paragraphs[i], new_text)
            for i, new_text in l3_plan.items():
                self.set_para_text(doc.paragraphs[i], new_text)
            report["numbering_fixes"] = len(num_plan)
            report["l3_promotions"] = len(l3_plan)

        # 引号转换
        if fix_quotes:
            self.apply_quotes(doc)

        # 空格清理
        if fix_spaces:
            report["spaces_removed"] = self.apply_spaces(doc)

        # 格式套用
        counts = self.format_document(doc, parse_result)
        report["format_counts"] = counts

        # 表格间距（须在format_document之后）
        report["table_gaps"] = self.apply_table_spacing(doc)

        # 输出
        if output_path is None:
            stem = os.path.splitext(os.path.basename(input_path))[0]
            output_path = os.path.join(os.path.dirname(input_path), f"{stem}_体制工具箱.docx")

        doc.save(output_path)
        report["output_path"] = output_path

        return output_path, report
