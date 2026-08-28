"""
内容检查器
检查公文内容的规范性，包括文种使用、行文关系、常见错误等
整合自 official-document-skill + gongwen-skill 的内容检查逻辑
"""

import re
from dataclasses import dataclass
from typing import List, Dict, Optional

from ..writing.doc_types import DocTypeRegistry
from ..writing.political_terms import PoliticalTermChecker


@dataclass
class ContentIssue:
    """内容问题"""
    severity: str       # error/warning/info
    category: str       # 问题类别
    location: str       # 位置
    description: str    # 问题描述
    suggestion: str     # 修复建议


class ContentChecker:
    """
    公文内容检查器
    检查文种使用、行文关系、常见格式错误、事实编造等
    """

    # 常见错误模式
    ERROR_PATTERNS = {
        "report_with_request": {
            "pattern": r'报告.*?(请予批准|请批准|请批示|请予审批)',
            "description": "报告中夹带请示事项",
            "suggestion": "报告不得夹带请示事项，如需批准应使用请示文种",
            "severity": "error",
        },
        "request_multi_matter": {
            "pattern": None,  # 需要特殊检测
            "description": "请示一文多事",
            "suggestion": "请示应一文一事",
            "severity": "error",
        },
        "title_redundancy": {
            "pattern": r'关于.*?(请求批准|申请).*?的请示',
            "description": "请示标题语义重复",
            "suggestion": "请示标题不应包含'请求批准'等表述，直接写'关于XX的请示'",
            "severity": "warning",
        },
        "vague_subject": {
            "pattern": r'(相关部门|各单位|有关方面)',
            "description": "责任主体不明确",
            "suggestion": "应明确具体责任部门或单位",
            "severity": "warning",
        },
        "chatbot_tone": {
            "pattern": r'(当然可以|希望这对您有帮助|下面是|以下是|如需我继续)',
            "description": "包含聊天机器人式表达",
            "suggestion": "删除聊天机器人式表达，使用正式公文语言",
            "severity": "warning",
        },
        "ai_slogan": {
            "pattern": r'(赋能|聚力|抓手|闭环|生态|提质增效|走深走实|落地见效)',
            "description": "使用AI高频抽象词汇",
            "suggestion": "替换为具体表述，或补充具体内容支撑",
            "severity": "info",
        },
    }

    def __init__(self):
        self.doc_type_registry = DocTypeRegistry()
        self.political_checker = PoliticalTermChecker()

    def check_text(self, text: str, doc_type: Optional[str] = None) -> List[ContentIssue]:
        """
        检查文本内容

        Args:
            text: 公文文本
            doc_type: 文种代码（可选，用于文种特定检查）

        Returns:
            内容问题列表
        """
        issues = []

        # 1. 通用错误模式检查
        for code, pattern_info in self.ERROR_PATTERNS.items():
            if pattern_info["pattern"] is None:
                continue
            matches = re.findall(pattern_info["pattern"], text)
            if matches:
                issues.append(ContentIssue(
                    severity=pattern_info["severity"],
                    category=code,
                    location="全文",
                    description=f"{pattern_info['description']}（匹配：{matches[0][:20]}）",
                    suggestion=pattern_info["suggestion"],
                ))

        # 2. 文种特定检查
        if doc_type:
            issues.extend(self._check_by_doc_type(text, doc_type))

        # 3. 标题检查
        issues.extend(self._check_title(text))

        # 4. 主送机关检查
        issues.extend(self._check_recipient(text))

        # 5. 日期检查
        issues.extend(self._check_dates(text))

        # 6. 数字规范检查
        issues.extend(self._check_numbers(text))

        # 7. 政治表述规范检查
        political_raw = self.political_checker.check(text)
        for pi in political_raw:
            issues.append(ContentIssue(
                severity=pi.get('severity', 'warning'),
                category=pi.get('type', '政治表述'),
                location='位置' + str(pi.get('position', '')),
                description='不规范表述：' + pi.get('wrong', ''),
                suggestion='建议改为：' + pi.get('correct', '') + '。' + pi.get('note', ''),
            ))

        return issues

    def _check_by_doc_type(self, text: str, doc_type: str) -> List[ContentIssue]:
        """根据文种进行特定检查"""
        issues = []
        spec = self.doc_type_registry.get(doc_type)
        if not spec:
            return issues

        # 请示检查
        if doc_type == "request":
            # 检查是否一文一事（粗略检测：多个请求事项）
            request_patterns = [r'请求.*?[，。；]', r'申请.*?[，。；]', r'拟.*?[，。；]']
            request_count = 0
            for p in request_patterns:
                request_count += len(re.findall(p, text))
            if request_count > 3:
                issues.append(ContentIssue(
                    severity="warning",
                    category="请示规范",
                    location="全文",
                    description=f"检测到{request_count}处请求表述，可能存在一文多事",
                    suggestion="请示应一文一事，如涉及多个事项请分别行文",
                ))

            # 检查结语
            if not re.search(r'(妥否.*?请批示|以上请示.*?请批复|当否.*?请批示)', text):
                issues.append(ContentIssue(
                    severity="info",
                    category="请示规范",
                    location="文末",
                    description="未检测到标准请示结语",
                    suggestion="请示结尾应使用'妥否，请批示'或'以上请示，请批复'",
                ))

        # 报告检查
        elif doc_type == "report":
            if re.search(r'(请予批准|请批准|请批示|请予审批)', text):
                issues.append(ContentIssue(
                    severity="error",
                    category="报告规范",
                    location="全文",
                    description="报告中夹带请示事项",
                    suggestion="报告不得夹带请示事项，如需批准应另行使用请示",
                ))

        # 函检查
        elif doc_type == "letter":
            if not re.search(r'(特此函告|特此函复|盼复|请予函复)', text):
                issues.append(ContentIssue(
                    severity="info",
                    category="函的规范",
                    location="文末",
                    description="未检测到标准函的结语",
                    suggestion="函结尾应使用'特此函告'/'特此函复'/'盼复'等",
                ))

        return issues

    def _check_title(self, text: str) -> List[ContentIssue]:
        """检查标题规范"""
        issues = []
        lines = text.split('\n')
        title_line = None
        for line in lines[:5]:
            line = line.strip()
            if line and len(line) > 5:
                title_line = line
                break

        if not title_line:
            return issues

        # 检查标题是否包含文种
        doc_type_names = ['通知', '通报', '报告', '请示', '批复', '函', '纪要',
                          '决定', '通告', '公告', '意见', '议案', '方案', '总结', '计划']
        has_type = any(t in title_line for t in doc_type_names)
        if not has_type and len(title_line) < 30:
            issues.append(ContentIssue(
                severity="warning",
                category="标题规范",
                location="标题",
                description="标题中未明确文种",
                suggestion="标题格式应为'发文机关+关于+事由+的+文种'",
            ))

        # 检查标题语义重复
        if re.search(r'关于.*?(请求批准|申请).*?的请示', title_line):
            issues.append(ContentIssue(
                severity="warning",
                category="标题规范",
                location="标题",
                description="请示标题语义重复（包含'请求批准'+请示）",
                suggestion="直接写'关于XX的请示'，不包含'请求批准'",
            ))

        return issues

    def _check_recipient(self, text: str) -> List[ContentIssue]:
        """检查主送机关"""
        issues = []
        lines = text.split('\n')
        for line in lines[:10]:
            line = line.strip()
            if line.endswith('：') or line.endswith(':'):
                if '相关部门' in line or '各单位' in line:
                    issues.append(ContentIssue(
                        severity="warning",
                        category="主送机关",
                        location="主送机关行",
                        description="主送机关使用模糊表述",
                        suggestion="应明确具体主送机关名称",
                    ))
                break
        return issues

    def _check_dates(self, text: str) -> List[ContentIssue]:
        """检查日期格式"""
        issues = []
        # 检查是否使用了不规范的日期格式
        if re.search(r'\d{4}年\d{1,2}月\d{1,2}日', text):
            pass  # 规范格式
        elif re.search(r'\d{4}-\d{1,2}-\d{1,2}', text):
            issues.append(ContentIssue(
                severity="info",
                category="日期格式",
                location="全文",
                description="使用了横杠分隔的日期格式",
                suggestion="公文成文日期应使用'2026年8月25日'格式",
            ))
        return issues

    def _check_numbers(self, text: str) -> List[ContentIssue]:
        """检查数字使用规范"""
        issues = []
        # 检查结构层次序数是否规范
        # 一级：一、  二级：（一）  三级：1.  四级：（1）
        h1_pattern = r'[一二三四五六七八九十]+、'
        h2_pattern = r'[（(][一二三四五六七八九十]+[）)]'
        h3_pattern = r'\d+\.'
        h4_pattern = r'[（(]\d+[）)]'

        # 检查是否有不规范的编号如 1.1
        if re.search(r'\d+\.\d+', text):
            issues.append(ContentIssue(
                severity="warning",
                category="数字规范",
                location="全文",
                description="使用了数字分级编号（如1.1）",
                suggestion="公文结构层次序数应为：一、→（一）→ 1. →（1）",
            ))

        return issues

    def generate_report(self, issues: List[ContentIssue], format: str = "markdown") -> str:
        """生成内容检查报告"""
        if format == "json":
            import json
            return json.dumps([{
                "severity": i.severity,
                "category": i.category,
                "location": i.location,
                "description": i.description,
                "suggestion": i.suggestion,
            } for i in issues], ensure_ascii=False, indent=2)

        error_count = sum(1 for i in issues if i.severity == "error")
        warning_count = sum(1 for i in issues if i.severity == "warning")
        info_count = sum(1 for i in issues if i.severity == "info")

        lines = [
            "# 公文内容检查报告",
            "",
            f"**总计**：{len(issues)} 个问题（错误 {error_count}，警告 {warning_count}，提示 {info_count}）",
            "",
        ]

        if not issues:
            lines.append("✅ 未发现内容问题。")
            return "\n".join(lines)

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
