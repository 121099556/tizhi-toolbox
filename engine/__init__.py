"""
体制技能工具箱 - 核心引擎
整合公文格式化、撰写、转换、检查、去AI味全流程能力
基于 GB/T 9704-2012 国家标准
"""

__version__ = "1.0.0"
__author__ = "体制技能工具箱整合项目"
__standard__ = "GB/T 9704-2012"

from .config import TizhiConfig, load_config, FormatSpec, AutoCorrectOptions

__all__ = [
    "TizhiConfig",
    "load_config",
    "FormatSpec",
    "AutoCorrectOptions",
    "__version__",
]
