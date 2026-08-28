"""
公文生成器
根据文种类型和用户输入生成结构化公文草稿
整合自 official-document-skill + gongwen-skill 的生成逻辑
"""

import os
from typing import Optional, Dict, List, Any
from dataclasses import dataclass, field

try:
    from docx import Document
    from docx.shared import Pt, Cm
    from docx.enum.text import WD_ALIGN_PARAGRAPH
except ImportError:
    Document = None


@dataclass
class DocumentSpec:
    """公文生成规格"""
    doc_type: str = "notice"           # 文种类型
    title: str = ""                     # 标题
    issuer: str = ""                    # 发文机关
    recipient: str = ""                 # 主送机关
    body: List[str] = field(default_factory=list)  # 正文段落
    attachments: List[str] = field(default_factory=list)  # 附件
    date: str = ""                      # 成文日期
    doc_number: str = ""                # 发文字号
    extra: Dict[str, Any] = field(default_factory=dict)  # 扩展字段


# 文种结构模板
DOC_TYPE_STRUCTURES = {
    "notice": {
        "name": "通知",
        "structure": ["背景依据", "通知事项", "工作要求", "执行时限"],
        "closing": "特此通知。",
        "relationship": "下行/平行",
    },
    "report": {
        "name": "报告",
        "structure": ["基本情况", "主要做法", "成效经验", "问题不足", "下一步安排"],
        "closing": "特此报告。",
        "relationship": "上行",
    },
    "request": {
        "name": "请示",
        "structure": ["请示缘由", "政策依据", "具体困难", "请求事项"],
        "closing": "妥否，请批示。",
        "relationship": "上行",
        "constraints": ["一文一事", "一般只送一个主送机关"],
    },
    "reply": {
        "name": "批复",
        "structure": ["引述来文", "批复意见", "执行要求"],
        "closing": "此复。",
        "relationship": "下行",
    },
    "letter": {
        "name": "函",
        "structure": ["致函缘由", "商洽/询问/答复事项", "希望/请求"],
        "closing": "特此函告。",
        "relationship": "平行",
    },
    "minutes": {
        "name": "会议纪要",
        "structure": ["会议概况", "议定事项", "落实要求"],
        "closing": "",
        "relationship": "下行/内部",
    },
    "decision": {
        "name": "决定",
        "structure": ["决策依据", "决定事项", "执行要求"],
        "closing": "",
        "relationship": "下行",
    },
    "bulletin": {
        "name": "通报",
        "structure": ["事实情况", "评价/原因分析", "决定/要求"],
        "closing": "",
        "relationship": "下行",
    },
    "announcement": {
        "name": "通告",
        "structure": ["通告依据", "通告事项", "生效/执行要求"],
        "closing": "特此通告。",
        "relationship": "下行/面向社会",
    },
    "opinion": {
        "name": "意见",
        "structure": ["背景意义", "总体要求", "具体意见", "保障措施"],
        "closing": "",
        "relationship": "上行/下行/平行",
    },
    "work_plan": {
        "name": "工作方案",
        "structure": ["目标要求", "重点任务", "实施步骤", "责任分工", "保障措施"],
        "closing": "",
        "relationship": "内部",
    },
    "work_summary": {
        "name": "工作总结",
        "structure": ["总体情况", "主要做法", "成效经验", "问题不足", "下步安排"],
        "closing": "",
        "relationship": "上行/内部",
    },
    "brief": {
        "name": "简报",
        "structure": ["导语", "主要做法", "阶段成效", "经验启示"],
        "closing": "",
        "relationship": "内部",
    },
    "speech": {
        "name": "讲话稿",
        "structure": ["称谓", "开场", "形势认识", "重点任务", "落实要求", "收束"],
        "closing": "",
        "relationship": "下行/内部",
    },
    "research_report": {
        "name": "调研报告",
        "structure": ["调研背景", "现状分析", "问题原因", "对策建议"],
        "closing": "",
        "relationship": "上行/内部",
    },
    "proposal": {
        "name": "倡议书",
        "structure": ["背景意义", "倡议事项", "号召"],
        "closing": "",
        "relationship": "面向群体",
    },
    "public_letter": {
        "name": "公开信",
        "structure": ["称谓", "共情/说明", "事项内容", "期待"],
        "closing": "",
        "relationship": "面向特定群体",
    },
    "thank_letter": {
        "name": "感谢信",
        "structure": ["具体事迹", "影响意义", "感谢敬意"],
        "closing": "此致 敬礼！",
        "relationship": "平行/上行",
    },
    "policy_interpretation": {
        "name": "政策解读",
        "structure": ["政策依据", "核心变化", "适用对象", "办理流程", "问答提示"],
        "closing": "",
        "relationship": "面向公众",
        "party_work_report": {
        "name": "党建工作报告",
        "structure": ["总体情况", "主要工作及成效（政治引领/理论武装/基层基础/正风肃纪/融合互促）", "存在的主要问题", "下一步工作打算"],
        "closing": "特此报告。",
        "relationship": "上行",
    },
    "democratic_life": {
        "name": "民主生活会对照检查材料",
        "structure": ["存在的主要问题（理论学习/政治素质/能力本领/担当作为/工作作风/廉洁自律）", "产生问题的原因剖析", "今后努力方向和整改措施"],
        "closing": "",
        "relationship": "内部",
    },
    "party_lecture": {
        "name": "党课讲稿",
        "structure": ["引言", "主要内容（理论阐释+实践要求）", "结语号召"],
        "closing": "",
        "relationship": "下行/内部",
    },
    "discipline_inspection": {
        "name": "纪检监察文书",
        "structure": ["事实", "性质认定", "处理决定", "要求"],
        "closing": "",
        "relationship": "下行/内部",
    },
    "theme_education": {
        "name": "主题教育材料",
        "structure": ["总体要求", "目标任务", "工作安排", "组织领导", "整改台账"],
        "closing": "",
        "relationship": "内部",
    },
    "rectification_plan": {
        "name": "整改方案",
        "structure": ["指导思想", "整改目标", "整改内容及措施（问题表现+整改措施+责任单位+完成时限）", "实施步骤", "保障措施"],
        "closing": "",
        "relationship": "内部",
    },
    "situation_report": {
        "name": "情况报告",
        "structure": ["基本情况", "已采取的措施", "存在的问题及原因", "下一步工作打算"],
        "closing": "特此报告。",
        "relationship": "上行",
    },
    "work_report": {
        "name": "工作报告",
        "structure": ["主要工作及成效", "存在的主要问题", "下一步工作打算"],
        "closing": "特此报告。",
        "relationship": "上行",
    },
    "experience_material": {
        "name": "经验材料",
        "structure": ["基本情况", "主要做法", "成效经验", "启示"],
        "closing": "",
        "relationship": "内部/交流",
    },
    "debriefing_report": {
        "name": "述职报告",
        "structure": ["德", "能", "勤", "绩", "廉"],
        "closing": "",
        "relationship": "上行",
    },
},
    "party_work_report": {
        "name": "党建工作报告",
        "structure": ["总体情况", "主要工作及成效（政治引领/理论武装/基层基础/正风肃纪/融合互促）", "存在的主要问题", "下一步工作打算"],
        "closing": "特此报告。",
        "relationship": "上行",
    },
    "democratic_life": {
        "name": "民主生活会对照检查材料",
        "structure": ["存在的主要问题（理论学习/政治素质/能力本领/担当作为/工作作风/廉洁自律）", "产生问题的原因剖析", "今后努力方向和整改措施"],
        "closing": "",
        "relationship": "内部",
    },
    "party_lecture": {
        "name": "党课讲稿",
        "structure": ["引言", "主要内容（理论阐释+实践要求）", "结语号召"],
        "closing": "",
        "relationship": "下行/内部",
    },
    "discipline_inspection": {
        "name": "纪检监察文书",
        "structure": ["事实", "性质认定", "处理决定", "要求"],
        "closing": "",
        "relationship": "下行/内部",
    },
    "theme_education": {
        "name": "主题教育材料",
        "structure": ["总体要求", "目标任务", "工作安排", "组织领导", "整改台账"],
        "closing": "",
        "relationship": "内部",
    },
    "rectification_plan": {
        "name": "整改方案",
        "structure": ["指导思想", "整改目标", "整改内容及措施（问题表现+整改措施+责任单位+完成时限）", "实施步骤", "保障措施"],
        "closing": "",
        "relationship": "内部",
    },
    "situation_report": {
        "name": "情况报告",
        "structure": ["基本情况", "已采取的措施", "存在的问题及原因", "下一步工作打算"],
        "closing": "特此报告。",
        "relationship": "上行",
    },
    "work_report": {
        "name": "工作报告",
        "structure": ["主要工作及成效", "存在的主要问题", "下一步工作打算"],
        "closing": "特此报告。",
        "relationship": "上行",
    },
    "experience_material": {
        "name": "经验材料",
        "structure": ["基本情况", "主要做法", "成效经验", "启示"],
        "closing": "",
        "relationship": "内部/交流",
    },
    "debriefing_report": {
        "name": "述职报告",
        "structure": ["德", "能", "勤", "绩", "廉"],
        "closing": "",
        "relationship": "上行",
    },
}


class DocumentGenerator:
    """
    公文生成器
    根据文种规格生成结构化公文文档
    """

    def __init__(self):
        self.structures = DOC_TYPE_STRUCTURES

    def get_supported_types(self) -> List[str]:
        """获取支持的文种列表"""
        return list(self.structures.keys())

    def get_type_info(self, doc_type: str) -> Optional[dict]:
        """获取文种信息"""
        return self.structures.get(doc_type)

    def generate_title(self, spec: DocumentSpec) -> str:
        """
        生成公文标题
        标准格式：发文机关 + 关于 + 事由 + 的 + 文种
        """
        if spec.title:
            return spec.title

        type_info = self.structures.get(spec.doc_type, {})
        type_name = type_info.get("name", "通知")

        parts = []
        if spec.issuer:
            parts.append(spec.issuer)
        if spec.extra.get("subject"):
            parts.append(f"关于{spec.extra['subject']}的")
        parts.append(type_name)

        return "".join(parts) if parts else type_name

    def generate_markdown(self, spec: DocumentSpec) -> str:
        """
        生成 Markdown 格式的公文草稿

        Args:
            spec: 公文规格

        Returns:
            Markdown 格式文本
        """
        type_info = self.structures.get(spec.doc_type, {})
        type_name = type_info.get("name", "通知")
        structure = type_info.get("structure", [])
        closing = type_info.get("closing", "")

        lines = []

        # 标题
        title = self.generate_title(spec)
        lines.append(f"# {title}")
        lines.append("")

        # 发文字号
        if spec.doc_number:
            lines.append(f"**{spec.doc_number}**")
            lines.append("")

        # 主送机关
        if spec.recipient:
            lines.append(f"{spec.recipient}：")
            lines.append("")

        # 正文
        if spec.body:
            for para in spec.body:
                lines.append(para)
                lines.append("")
        else:
            # 生成结构提示
            for i, section in enumerate(structure, 1):
                lines.append(f"## {i}. {section}")
                lines.append("")
                lines.append(f"〔请填写{section}相关内容〕")
                lines.append("")

        # 结语
        if closing:
            lines.append(closing)
            lines.append("")

        # 附件
        if spec.attachments:
            lines.append("附件：")
            for i, att in enumerate(spec.attachments, 1):
                lines.append(f"{i}. {att}")
            lines.append("")

        # 落款
        if spec.issuer:
            lines.append(f"{' ' * 20}{spec.issuer}")
        if spec.date:
            lines.append(f"{' ' * 20}{spec.date}")
        elif spec.issuer:
            lines.append(f"{' ' * 20}〔成文日期〕")

        return "\n".join(lines)

    def generate_docx(self, spec: DocumentSpec, output_path: str) -> str:
        """
        生成 .docx 格式的公文模板

        Args:
            spec: 公文规格
            output_path: 输出文件路径

        Returns:
            输出文件路径
        """
        if Document is None:
            raise ImportError("需要 python-docx 库，请运行: pip install python-docx")

        doc = Document()

        # 页面设置
        for section in doc.sections:
            section.page_width = Cm(21.0)
            section.page_height = Cm(29.7)
            section.top_margin = Cm(3.7)
            section.bottom_margin = Cm(3.5)
            section.left_margin = Cm(2.8)
            section.right_margin = Cm(2.6)

        type_info = self.structures.get(spec.doc_type, {})
        structure = type_info.get("structure", [])
        closing = type_info.get("closing", "")

        # 标题
        title = self.generate_title(spec)
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(title)
        run.font.size = Pt(18)
        run.font.name = "方正小标宋简体"

        # 发文字号
        if spec.doc_number:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(spec.doc_number)
            run.font.size = Pt(16)

        # 主送机关
        if spec.recipient:
            p = doc.add_paragraph()
            run = p.add_run(f"{spec.recipient}：")
            run.font.size = Pt(16)
            run.font.name = "仿宋_GB2312"

        # 正文结构
        if spec.body:
            for para_text in spec.body:
                p = doc.add_paragraph()
                run = p.add_run(para_text)
                run.font.size = Pt(16)
                run.font.name = "仿宋_GB2312"
        else:
            for i, section_name in enumerate(structure, 1):
                # 一级标题
                p = doc.add_paragraph()
                run = p.add_run(f"{'一二三四五六七八九十'[i-1]}、{section_name}")
                run.font.size = Pt(16)
                run.font.name = "黑体"
                # 内容占位
                p = doc.add_paragraph()
                run = p.add_run(f"〔请填写{section_name}相关内容〕")
                run.font.size = Pt(16)
                run.font.name = "仿宋_GB2312"

        # 结语
        if closing:
            p = doc.add_paragraph()
            run = p.add_run(closing)
            run.font.size = Pt(16)
            run.font.name = "仿宋_GB2312"

        # 附件
        if spec.attachments:
            p = doc.add_paragraph()
            run = p.add_run("附件：")
            run.font.size = Pt(16)
            for i, att in enumerate(spec.attachments, 1):
                p = doc.add_paragraph()
                run = p.add_run(f"{i}. {att}")
                run.font.size = Pt(16)

        # 落款
        if spec.issuer:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            run = p.add_run(spec.issuer)
            run.font.size = Pt(16)
        if spec.date:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            run = p.add_run(spec.date)
            run.font.size = Pt(16)

        doc.save(output_path)
        return output_path
