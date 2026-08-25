"""
格式检查器
检查文档是否符合 GB/T 9704-2012 格式标准
整合自 gongwen-skill + format-xingwen-word 的检查逻辑
"""

import re
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple

try:
    from docx import Document
    from docx.shared import Pt
except ImportError:
    Document = None

from ..document.parser import DocumentParser, ParagraphRole


@dataclass
class FormatIssue:
    """格式问题"""
    severity: str       # error/warning/info
    category: str       # 问题类别
    location: str       # 位置描述
    description: str    # 问题描述
    suggestion: str     # 修复建议
    paragraph_index: Optional[int] = None


class FormatChecker:
    """
    公文格式检查器
    检查字体、字号、行距、页边距、缩进、编号等格式合规性
    """

    # 标准格式参数
    STANDARD = {
        "title_font": "方正小标宋简体",
        "title_size": 18,
        "body_font": "仿宋_GB2312",
        "body_size": 16,
        "h1_font": "黑体",
        "h1_size": 16,
        "h2_font": "楷体_GB2312",
        "h2_size": 16,
        "line_spacing": 1.25,
        "first_line_indent": 2,
        "margin_top": 3.7,
        "margin_bottom": 3.5,
        "margin_left": 2.8,
        "margin_right": 2.6,
        "page_width": 21.0,
        "page_height": 29.7,
    }

    def __init__(self, strict: bool = False):
        self.strict = strict
        self.parser = DocumentParser()

    def check_file(self, file_path: str) -> List[FormatIssue]:
        """检查文件格式"""
        if Document is None:
            raise ImportError("需要 python-docx 库")

        doc = Document(file_path)
        return self.check_document(doc)

    def check_document(self, doc) -> List[FormatIssue]:
        """
        检查文档格式

        Returns:
            格式问题列表
        """
        issues = []

        # 1. 页面设置检查
        issues.extend(self._check_page_setup(doc))

        # 2. 段落格式检查
        texts = [p.text.strip() for p in doc.paragraphs]
        parse_result = self.parser.parse(texts, table_count=len(doc.tables))

        for i, (p, role) in enumerate(zip(doc.paragraphs, parse_result.roles)):
            if role == ParagraphRole.EMPTY:
                continue
            issues.extend(self._check_paragraph(p, role, i))

        # 3. 编号规范检查
        issues.extend(self._check_numbering(parse_result))

        # 4. 表格检查
        issues.extend(self._check_tables(doc))

        # 5. 整体结构检查
        issues.extend(self._check_structure(parse_result))

        return issues

    def _check_page_setup(self, doc) -> List[FormatIssue]:
        """检查页面设置"""
        issues = []
        for idx, section in enumerate(doc.sections):
            loc = f"第{idx + 1}节"

            # 页边距
            margins = {
                "上": (section.top_margin.cm, self.STANDARD["margin_top"]),
                "下": (section.bottom_margin.cm, self.STANDARD["margin_bottom"]),
                "左": (section.left_margin.cm, self.STANDARD["margin_left"]),
                "右": (section.right_margin.cm, self.STANDARD["margin_right"]),
            }
            for name, (actual, standard) in margins.items():
                if abs(actual - standard) > 0.1:
                    issues.append(FormatIssue(
                        severity="warning",
                        category="页边距",
                        location=loc,
                        description=f"{name}边距为{actual:.1f}cm，标准为{standard}cm",
                        suggestion=f"调整{name}边距为{standard}cm",
                    ))

            # 页面大小
            if abs(section.page_width.cm - self.STANDARD["page_width"]) > 0.1:
                issues.append(FormatIssue(
                    severity="error",
                    category="页面大小",
                    location=loc,
                    description=f"页面宽度为{section.page_width.cm:.1f}cm，标准A4为21.0cm",
                    suggestion="调整页面大小为A4",
                ))

        return issues

    def _check_paragraph(self, p, role: ParagraphRole, idx: int) -> List[FormatIssue]:
        """检查段落格式"""
        issues = []
        loc = f"第{idx + 1}段"

        if not p.runs:
            return issues

        # 获取第一个run的字体信息
        run = p.runs[0]
        font_name = run.font.name
        font_size = run.font.size.pt if run.font.size else None

        # 根据角色确定标准字体
        role_key = role.value if hasattr(role, 'value') else str(role)
        standard_font = self.STANDARD.get(f"{role_key}_font", self.STANDARD["body_font"])
        standard_size = self.STANDARD.get(f"{role_key}_size", self.STANDARD["body_size"])

        # 字体检查
        if font_name and font_name != standard_font:
            # 检查东亚字体
            rpr = run._r.find('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}rPr')
            if rpr is not None:
                rfonts = rpr.find('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}rFonts')
                if rfonts is not None:
                    east_asia = rfonts.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}eastAsia')
                    if east_asia and east_asia != standard_font:
                        issues.append(FormatIssue(
                            severity="warning",
                            category="字体",
                            location=loc,
                            description=f"字体为{east_asia}，标准为{standard_font}",
                            suggestion=f"将字体改为{standard_font}",
                            paragraph_index=idx,
                        ))

        # 字号检查
        if font_size and abs(font_size - standard_size) > 0.5:
            issues.append(FormatIssue(
                severity="warning",
                category="字号",
                location=loc,
                description=f"字号为{font_size:.1f}pt，标准为{standard_size}pt",
                suggestion=f"将字号改为{standard_size}pt",
                paragraph_index=idx,
            ))

        # 首行缩进检查（正文和标题）
        if role in (ParagraphRole.BODY, ParagraphRole.H1, ParagraphRole.H2):
            pPr = p._p.find('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}pPr')
            if pPr is not None:
                ind = pPr.find('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}ind')
                if ind is None:
                    issues.append(FormatIssue(
                        severity="warning",
                        category="首行缩进",
                        location=loc,
                        description="未设置首行缩进",
                        suggestion="设置首行缩进2字符",
                        paragraph_index=idx,
                    ))

        # 颜色检查（公文应为黑色）
        if run.font.color and run.font.color.rgb:
            rgb = run.font.color.rgb
            if str(rgb) != "000000":
                issues.append(FormatIssue(
                    severity="info",
                    category="文字颜色",
                    location=loc,
                    description=f"文字颜色为#{rgb}，公文标准为黑色",
                    suggestion="将文字颜色改为黑色",
                    paragraph_index=idx,
                ))

        return issues

    def _check_numbering(self, parse_result) -> List[FormatIssue]:
        """检查编号规范"""
        issues = []
        roles = parse_result.roles
        texts = parse_result.texts

        # 检查编号跳级
        h1_seen = False
        h2_seen = False
        for i, (role, text) in enumerate(zip(roles, texts)):
            if role == ParagraphRole.H1:
                h1_seen = True
                h2_seen = False
            elif role == ParagraphRole.H2:
                if not h1_seen:
                    issues.append(FormatIssue(
                        severity="warning",
                        category="编号层级",
                        location=f"第{i + 1}段",
                        description="二级标题出现在一级标题之前",
                        suggestion="先使用一级标题「一、」，再使用二级标题「（一）」",
                        paragraph_index=i,
                    ))
                h2_seen = True
            elif role == ParagraphRole.H4:
                if not h2_seen:
                    issues.append(FormatIssue(
                        severity="warning",
                        category="编号层级",
                        location=f"第{i + 1}段",
                        description="四级标题「（1）」出现在二级标题之前，可能跳级",
                        suggestion="公文层级为 一、→（一）→ 1. →（1），不允许跳级",
                        paragraph_index=i,
                    ))

        # 检查数字分级编号（AI常写1.1，公文标准是（一））
        for i, (role, text) in enumerate(zip(roles, texts)):
            if role == ParagraphRole.H2 and re.match(r'^\s*\d+\.\d+', text):
                issues.append(FormatIssue(
                    severity="warning",
                    category="编号格式",
                    location=f"第{i + 1}段",
                    description=f"二级标题使用数字分级「{text[:10]}」，公文标准为「（一）」式",
                    suggestion="将数字分级改为中文括号序号，如「1.1」改为「（一）」",
                    paragraph_index=i,
                ))

        return issues

    def _check_tables(self, doc) -> List[FormatIssue]:
        """检查表格格式"""
        issues = []
        for t_idx, table in enumerate(doc.tables):
            loc = f"第{t_idx + 1}个表格"
            # 检查表格是否居中
            if table.alignment is not None and str(table.alignment) != "CENTER (1)":
                issues.append(FormatIssue(
                    severity="info",
                    category="表格",
                    location=loc,
                    description="表格未居中对齐",
                    suggestion="将表格设置为居中对齐",
                ))
        return issues

    def _check_structure(self, parse_result) -> List[FormatIssue]:
        """检查文档整体结构"""
        issues = []
        roles = parse_result.roles

        # 检查是否有标题
        if not any(r == ParagraphRole.TITLE for r in roles):
            issues.append(FormatIssue(
                severity="error",
                category="文档结构",
                location="全文",
                description="未识别到公文标题",
                suggestion="添加公文标题，格式为「发文机关+关于+事由+的+文种」",
            ))

        # 检查是否有落款
        non_empty = [r for r in roles if r != ParagraphRole.EMPTY]
        if len(non_empty) > 3:
            last_roles = non_empty[-3:]
            if not any(r in (ParagraphRole.SIGN_UNIT, ParagraphRole.SIGN_DATE) for r in last_roles):
                issues.append(FormatIssue(
                    severity="info",
                    category="文档结构",
                    location="文末",
                    description="未识别到落款（发文机关+成文日期）",
                    suggestion="在文末添加发文机关名称和成文日期，右对齐",
                ))

        return issues

    def generate_report(self, issues: List[FormatIssue], format: str = "markdown") -> str:
        """
        生成检查报告

        Args:
            issues: 格式问题列表
            format: 报告格式（markdown/json/text）

        Returns:
            格式化的报告文本
        """
        if format == "json":
            import json
            return json.dumps([{
                "severity": i.severity,
                "category": i.category,
                "location": i.location,
                "description": i.description,
                "suggestion": i.suggestion,
            } for i in issues], ensure_ascii=False, indent=2)

        if format == "text":
            lines = [f"共发现 {len(issues)} 个格式问题", "=" * 50]
            for i, issue in enumerate(issues, 1):
                lines.append(f"{i}. [{issue.severity.upper()}] {issue.category} - {issue.location}")
                lines.append(f"   问题：{issue.description}")
                lines.append(f"   建议：{issue.suggestion}")
                lines.append("")
            return "\n".join(lines)

        # markdown
        error_count = sum(1 for i in issues if i.severity == "error")
        warning_count = sum(1 for i in issues if i.severity == "warning")
        info_count = sum(1 for i in issues if i.severity == "info")

        lines = [
            "# 公文格式检查报告",
            "",
            f"**总计**：{len(issues)} 个问题（错误 {error_count}，警告 {warning_count}，提示 {info_count}）",
            "",
        ]

        if not issues:
            lines.append("✅ 未发现格式问题，文档符合 GB/T 9704-2012 标准。")
            return "\n".join(lines)

        # 按严重程度分组
        for severity in ["error", "warning", "info"]:
            severity_issues = [i for i in issues if i.severity == severity]
            if not severity_issues:
                continue
            icon = "❌" if severity == "error" else "⚠️" if severity == "warning" else "ℹ️"
            label = "错误" if severity == "error" else "警告" if severity == "warning" else "提示"
            lines.append(f"## {icon} {label}（{len(severity_issues)}个）")
            lines.append("")
            for idx, issue in enumerate(severity_issues, 1):
                lines.append(f"### {idx}. {issue.category} - {issue.location}")
                lines.append(f"- **问题**：{issue.description}")
                lines.append(f"- **建议**：{issue.suggestion}")
                lines.append("")

        return "\n".join(lines)
