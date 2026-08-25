"""
体制技能工具箱 - 模块入口
使用方式：python -m engine <command> [args]
或重命名为 tizhi 包后：python -m tizhi <command> [args]
"""

import sys
from .cli import main

if __name__ == "__main__":
    sys.exit(main())
