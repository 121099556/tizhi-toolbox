"""
文档处理模块
整合文档解析、格式化、转换、生成能力
"""

from .parser import DocumentParser, ParagraphRole
from .formatter import DocumentFormatter
from .converter import DocumentConverter
from .generator import DocumentGenerator
from .markdown_converter import MarkdownConverter
from .font_utils import FontManager

__all__ = [
    "DocumentParser",
    "ParagraphRole",
    "DocumentFormatter",
    "DocumentConverter",
    "DocumentGenerator",
    "MarkdownConverter",
    "FontManager",
]
