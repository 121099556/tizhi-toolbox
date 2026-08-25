"""
写作辅助模块
整合文种规范、风格指南、模板、去AI味能力
"""

from .doc_types import DocTypeRegistry, DocTypeSpec
from .style_guide import StyleGuide
from .humanizer import Humanizer, AIPatternDetector

__all__ = [
    "DocTypeRegistry",
    "DocTypeSpec",
    "StyleGuide",
    "Humanizer",
    "AIPatternDetector",
]
