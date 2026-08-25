"""
Markdown 转公文转换器
将 Markdown 格式的公文草稿转换为标准 .docx 公文
整合自 gongwen-skill 的 md2docx 逻辑
"""

import re
import os
from typing import List, Tuple, Optional

try:
    from docx import Document
    from docx.shared import Pt, Cm, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
except ImportError:
    Document = None


class MarkdownConverter:
    """
    Markdown 转公文转换器
    支持标题、列表、粗体、引用等 Markdown 语法到公文格式的映射
    """

    # 标题级别映射
    HEADING_MAP = {
        1: ("方正小标宋简体", 18, WD_ALIGN_PARAGRAPH.CENTER, 0),    # 标题
        2: ("黑体", 16, WD_ALIGN_PARAGRAPH.JUSTIFY, 2),              # 一级标题
        3: ("楷体_GB2312", 16, WD_ALIGN_PARAGRAPH.JUSTIFY, 2),       # 二级标题
        4: ("仿宋_GB2312", 16, WD_ALIGN_PARAGRAPH.JUSTIFY, 2),       # 三级标题
    }

    # 中文序号映射
    CN_NUMS = ['一', '二', '三', '四', '五', '六', '七', '八', '九', '十']

    def __init__(self):
        self._list_counter = {}

    def parse_markdown(self, md_text: str) -> List[Tuple[str, str, dict]]:
        """
        解析 Markdown 文本为段落列表

        Args:
            md_text: Markdown 文本

        Returns:
            [(段落类型, 文本内容, 属性字典), ...]
            类型: heading/paragraph/list_item/quote/block_code/hr/table
        """
        lines = md_text.split('\n')
        paragraphs = []
        i = 0

        while i < len(lines):
            line = lines[i]

            # 空行
            if not line.strip():
                i += 1
                continue

            # 标题
            heading_match = re.match(r'^(#{1,6})\s+(.+)$', line)
            if heading_match:
                level = len(heading_match.group(1))
                text = heading_match.group(2).strip()
                paragraphs.append(('heading', text, {'level': level}))
                i += 1
                continue

            # 水平线
            if re.match(r'^[-*_]{3,}\s*$', line):
                paragraphs.append(('hr', '', {}))
                i += 1
                continue

            # 引用
            if line.startswith('>'):
                quote_lines = []
                while i < len(lines) and lines[i].startswith('>'):
                    quote_lines.append(lines[i].lstrip('> '))
                    i += 1
                paragraphs.append(('quote', '\n'.join(quote_lines), {}))
                continue

            # 代码块
            if line.strip().startswith('```'):
                code_lines = []
                i += 1
                while i < len(lines) and not lines[i].strip().startswith('```'):
                    code_lines.append(lines[i])
                    i += 1
                i += 1  # 跳过结束标记
                paragraphs.append(('block_code', '\n'.join(code_lines), {}))
                continue

            # 无序列表
            if re.match(r'^[\s]*[-*+]\s+', line):
                list_items = []
                while i < len(lines) and re.match(r'^[\s]*[-*+]\s+', lines[i]):
                    item_text = re.sub(r'^[\s]*[-*+]\s+', '', lines[i])
                    list_items.append(item_text)
                    i += 1
                paragraphs.append(('list', '\n'.join(list_items), {'ordered': False}))
                continue

            # 有序列表
            if re.match(r'^[\s]*\d+[.、)]\s+', line):
                list_items = []
                while i < len(lines) and re.match(r'^[\s]*\d+[.、)]\s+', lines[i]):
                    item_text = re.sub(r'^[\s]*\d+[.、)]\s+', '', lines[i])
                    list_items.append(item_text)
                    i += 1
                paragraphs.append(('list', '\n'.join(list_items), {'ordered': True}))
                continue

            # 普通段落（可能跨多行）
            para_lines = [line]
            i += 1
            while i < len(lines) and lines[i].strip() and not re.match(
                    r'^(#{1,6}\s|[-*_]{3,}|>|```|[\s]*[-*+]\s+|[\s]*\d+[.、)]\s+)', lines[i]):
                para_lines.append(lines[i])
                i += 1
            paragraphs.append(('paragraph', ' '.join(para_lines), {}))

        return paragraphs

    def _set_run_font(self, run, font_name: str, size: float, bold: bool = False):
        """设置 run 的字体（中文+西文分流）"""
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = RGBColor(0, 0, 0)
        rpr = run._r.get_or_add_rPr()
        rfonts = rpr.find(qn('w:rFonts'))
        if rfonts is None:
            rfonts = OxmlElement('w:rFonts')
            rpr.insert(0, rfonts)
        rfonts.set(qn('w:eastAsia'), font_name)
        rfonts.set(qn('w:ascii'), 'Times New Roman')
        rfonts.set(qn('w:hAnsi'), 'Times New Roman')

    def _set_line_spacing(self, p, mult: float = 1.25):
        """设置行距"""
        pPr = p._p.get_or_add_pPr()
        spacing = pPr.find(qn('w:spacing'))
        if spacing is None:
            spacing = OxmlElement('w:spacing')
            pPr.append(spacing)
        spacing.set(qn('w:line'), str(int(240 * mult)))
        spacing.set(qn('w:lineRule'), 'auto')

    def _set_first_line_indent(self, p, chars: float = 2):
        """设置首行缩进"""
        if chars <= 0:
            return
        pPr = p._p.get_or_add_pPr()
        ind = pPr.find(qn('w:ind'))
        if ind is None:
            ind = OxmlElement('w:ind')
            pPr.append(ind)
        ind.set(qn('w:firstLineChars'), str(int(chars * 100)))
        ind.set(qn('w:firstLine'), str(int(chars * 16 * 20)))

    def convert(self, md_text: str, output_path: str,
                title: Optional[str] = None) -> str:
        """
        将 Markdown 文本转换为 .docx 公文

        Args:
            md_text: Markdown 文本
            output_path: 输出文件路径
            title: 自定义标题（覆盖Markdown中的一级标题）

        Returns:
            输出文件路径
        """
        if Document is None:
            raise ImportError("需要 python-docx 库")

        doc = Document()

        # 页面设置
        for section in doc.sections:
            section.page_width = Cm(21.0)
            section.page_height = Cm(29.7)
            section.top_margin = Cm(3.7)
            section.bottom_margin = Cm(3.5)
            section.left_margin = Cm(2.8)
            section.right_margin = Cm(2.6)

        paragraphs = self.parse_markdown(md_text)

        for ptype, text, attrs in paragraphs:
            if ptype == 'heading':
                level = min(attrs.get('level', 1), 4)
                font_name, size, align, indent = self.HEADING_MAP[level]

                if level == 1 and title:
                    text = title

                p = doc.add_paragraph()
                p.alignment = align
                self._set_line_spacing(p)
                self._set_first_line_indent(p, indent)
                run = p.add_run(text)
                self._set_run_font(run, font_name, size, bold=(level <= 2))

            elif ptype == 'paragraph':
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                self._set_line_spacing(p)
                self._set_first_line_indent(p, 2)
                # 处理粗体
                self._add_formatted_text(p, text)

            elif ptype == 'list':
                items = text.split('\n')
                ordered = attrs.get('ordered', False)
                for idx, item in enumerate(items, 1):
                    p = doc.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                    self._set_line_spacing(p)
                    self._set_first_line_indent(p, 2)
                    if ordered:
                        prefix = f"{idx}. "
                    else:
                        prefix = "• "
                    run = p.add_run(prefix + item)
                    self._set_run_font(run, "仿宋_GB2312", 16)

            elif ptype == 'quote':
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                self._set_line_spacing(p)
                self._set_first_line_indent(p, 2)
                run = p.add_run(text)
                self._set_run_font(run, "楷体_GB2312", 16)
                run.italic = True

            elif ptype == 'block_code':
                p = doc.add_paragraph()
                self._set_line_spacing(p, 1.0)
                run = p.add_run(text)
                self._set_run_font(run, "Consolas", 10.5)

            elif ptype == 'hr':
                p = doc.add_paragraph()
                run = p.add_run("—" * 30)
                self._set_run_font(run, "仿宋_GB2312", 16)

        doc.save(output_path)
        return output_path

    def _add_formatted_text(self, p, text: str):
        """添加带格式的文本（支持**粗体**）"""
        parts = re.split(r'(\*\*.+?\*\*)', text)
        for part in parts:
            if part.startswith('**') and part.endswith('**'):
                run = p.add_run(part[2:-2])
                self._set_run_font(run, "仿宋_GB2312", 16, bold=True)
            else:
                run = p.add_run(part)
                self._set_run_font(run, "仿宋_GB2312", 16)

    def convert_file(self, input_path: str, output_path: Optional[str] = None) -> str:
        """
        从文件转换

        Args:
            input_path: 输入 .md 文件路径
            output_path: 输出 .docx 文件路径

        Returns:
            输出文件路径
        """
        with open(input_path, 'r', encoding='utf-8') as f:
            md_text = f.read()

        if output_path is None:
            stem = os.path.splitext(input_path)[0]
            output_path = f"{stem}.docx"

        return self.convert(md_text, output_path)
