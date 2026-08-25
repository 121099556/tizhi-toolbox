"""
配置管理模块
统一管理格式规格、自动修正选项、文种配置、输出偏好
"""

import os
from dataclasses import dataclass, field
from typing import Dict, Any, Optional

try:
    import yaml
except ImportError:
    yaml = None


@dataclass
class FormatSpec:
    """格式规格数据类"""
    name: str = "国标(GB/T 9704-2012)"
    page_size: str = "A4"
    margin_top: float = 3.7
    margin_bottom: float = 3.5
    margin_left: float = 2.8
    margin_right: float = 2.6
    title_font_cn: str = "方正小标宋简体"
    title_font_en: str = "Times New Roman"
    title_size: float = 18.0
    body_font_cn: str = "仿宋_GB2312"
    body_font_en: str = "Times New Roman"
    body_size: float = 16.0
    body_line_spacing: float = 1.25
    body_first_line_indent: float = 2.0
    heading1_font: str = "黑体"
    heading1_size: float = 16.0
    heading2_font: str = "楷体_GB2312"
    heading2_size: float = 16.0
    heading3_font: str = "仿宋_GB2312"
    heading3_size: float = 16.0
    heading4_font: str = "仿宋_GB2312"
    heading4_size: float = 16.0
    signature_font: str = "仿宋_GB2312"
    signature_size: float = 16.0
    table_font: str = "仿宋_GB2312"
    table_size: float = 16.0


@dataclass
class AutoCorrectOptions:
    """自动修正选项"""
    fix_numbering: bool = True
    fix_quotes: bool = True
    fix_spaces: bool = True
    fix_heading_level: bool = True
    color_to_black: bool = True
    remove_extra_bold: bool = True


@dataclass
class OutputOptions:
    """输出配置"""
    suffix: str = "_体制工具箱"
    overwrite: bool = False
    preserve_original: bool = True
    report_format: str = "markdown"


@dataclass
class TizhiConfig:
    """体制技能工具箱统一配置"""
    format_spec: FormatSpec = field(default_factory=FormatSpec)
    auto_correct: AutoCorrectOptions = field(default_factory=AutoCorrectOptions)
    output: OutputOptions = field(default_factory=OutputOptions)
    doc_types: list = field(default_factory=lambda: [
        "notice", "bulletin", "report", "request", "reply", "letter",
        "minutes", "decision", "announcement", "proclamation", "opinion",
        "motion", "work_plan", "work_summary", "brief", "speech",
        "report_material", "research_report", "proposal", "public_letter",
        "thank_letter", "policy_interpretation", "theory_comment"
    ])
    humanizer_rules: list = field(default_factory=lambda: [
        "inflated_significance", "promotional_language", "superficial_ing_analysis",
        "vague_attribution", "formulaic_challenges", "ai_vocabulary",
        "copula_avoidance", "negative_parallelism", "rule_of_three",
        "synonym_cycling", "false_range", "em_dash_overuse", "bold_overuse",
        "inline_heading_lists", "emoji_overuse", "chatbot_artifacts",
        "knowledge_cutoff_disclaimers", "sycophantic_tone", "filler_phrases",
        "over_qualification", "generic_positive_conclusions"
    ])
    checker_strict: bool = False
    raw_config: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TizhiConfig":
        """从字典加载配置"""
        config = cls()
        config.raw_config = data

        if "format" in data:
            fmt = data["format"]
            preset_name = fmt.get("default_preset", "national_standard")
            presets = fmt.get("presets", {})
            if preset_name in presets:
                preset = presets[preset_name]
                if "name" in preset:
                    config.format_spec.name = preset["name"]
                if "page" in preset:
                    page = preset["page"]
                    config.format_spec.page_size = page.get("size", "A4")
                    config.format_spec.margin_top = page.get("margin_top", 3.7)
                    config.format_spec.margin_bottom = page.get("margin_bottom", 3.5)
                    config.format_spec.margin_left = page.get("margin_left", 2.8)
                    config.format_spec.margin_right = page.get("margin_right", 2.6)

        if "auto_correct" in data:
            ac = data["auto_correct"]
            config.auto_correct.fix_numbering = ac.get("fix_numbering", True)
            config.auto_correct.fix_quotes = ac.get("fix_quotes", True)
            config.auto_correct.fix_spaces = ac.get("fix_spaces", True)

        if "output" in data:
            out = data["output"]
            config.output.suffix = out.get("suffix", "_体制工具箱")
            config.output.report_format = out.get("report_format", "markdown")

        if "doc_types" in data:
            config.doc_types = data["doc_types"]

        return config


def load_config(config_path: Optional[str] = None) -> TizhiConfig:
    """
    加载配置文件
    优先级：指定路径 > 当前目录config.yaml > 内置默认
    """
    if config_path and os.path.exists(config_path):
        if yaml:
            with open(config_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f) or {}
            return TizhiConfig.from_dict(data)

    local_config = os.path.join(os.getcwd(), "config.yaml")
    if os.path.exists(local_config) and yaml:
        with open(local_config, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        return TizhiConfig.from_dict(data)

    return TizhiConfig()
