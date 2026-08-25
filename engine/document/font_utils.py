"""
字体工具模块
处理中英文字体分流、东亚字体提示、字体安装检测
整合自 gongwen-format-skill + gongwen-skill 的字体处理逻辑
"""

import os
import re
from typing import Optional, Tuple

try:
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
except ImportError:
    qn = None
    OxmlElement = None


# 标准公文字体
STANDARD_FONTS = {
    "title": "方正小标宋简体",
    "body": "仿宋_GB2312",
    "heading1": "黑体",
    "heading2": "楷体_GB2312",
    "western": "Times New Roman",
}

# 字体别名映射（常见变体 → 标准名）
FONT_ALIASES = {
    "仿宋": "仿宋_GB2312",
    "仿宋_GB2312": "仿宋_GB2312",
    "FangSong": "仿宋_GB2312",
    "楷体": "楷体_GB2312",
    "楷体_GB2312": "楷体_GB2312",
    "KaiTi": "楷体_GB2312",
    "黑体": "黑体",
    "SimHei": "黑体",
    "方正小标宋简体": "方正小标宋简体",
    "方正小标宋简": "方正小标宋简体",
    "FZXiaoBiaoSong-B05S": "方正小标宋简体",
}


def has_ambiguous_cjk(text: str) -> bool:
    """
    检测文本是否含非ASCII字符（汉字、中文引号、省略号、破折号、全角标点等）。
    这类字符需要靠 w:hint 决定走东亚字体还是西文字体。
    """
    return any(ord(ch) > 0x7F for ch in text)


def set_run_fonts(rfonts, font_name: str, text: str, western_font: str = "Times New Roman"):
    """
    设置 run 的 rFonts 元素：
    - 中文（东亚）用 font_name
    - 数字/英文（西文）用 western_font
    - 含中文/中文标点的 run 加 hint=eastAsia，让两可字符跟随中文字体
    """
    if qn is None:
        return

    rfonts.set(qn('w:eastAsia'), font_name)
    rfonts.set(qn('w:ascii'), western_font)
    rfonts.set(qn('w:hAnsi'), western_font)
    rfonts.set(qn('w:cs'), western_font)

    if has_ambiguous_cjk(text):
        rfonts.set(qn('w:hint'), 'eastAsia')
    elif rfonts.get(qn('w:hint')) is not None:
        del rfonts.attrib[qn('w:hint')]

    # 清除主题字体引用
    for attr in ('w:asciiTheme', 'w:hAnsiTheme', 'w:eastAsiaTheme', 'w:cstheme'):
        if rfonts.get(qn(attr)) is not None:
            del rfonts.attrib[qn(attr)]


def normalize_font_name(font_name: str) -> str:
    """将字体名规范化为标准名称"""
    return FONT_ALIASES.get(font_name, font_name)


class FontManager:
    """
    字体管理器
    负责字体检测、字体映射、字体设置
    """

    def __init__(self, western_font: str = "Times New Roman"):
        self.western_font = western_font
        self._installed_fonts = None

    def get_font_for_role(self, role: str) -> Tuple[str, float]:
        """
        根据段落角色获取（字体名, 字号pt）

        Args:
            role: 段落角色（title/h1/h2/h3/h4/body/attachment/sign等）

        Returns:
            (字体名, 字号磅值)
        """
        role_fonts = {
            "title": (STANDARD_FONTS["title"], 18),
            "salutation": (STANDARD_FONTS["body"], 16),
            "h1": (STANDARD_FONTS["heading1"], 16),
            "h2": (STANDARD_FONTS["heading2"], 16),
            "h3": (STANDARD_FONTS["body"], 16),
            "h4": (STANDARD_FONTS["body"], 16),
            "body": (STANDARD_FONTS["body"], 16),
            "attachment": (STANDARD_FONTS["body"], 16),
            "sign_unit": (STANDARD_FONTS["body"], 16),
            "sign_date": (STANDARD_FONTS["body"], 16),
        }
        return role_fonts.get(role, (STANDARD_FONTS["body"], 16))

    def check_installed_fonts(self) -> dict:
        """
        检测系统中已安装的公文字体

        Returns:
            {字体名: 是否安装}
        """
        fonts_to_check = [
            "仿宋_GB2312", "方正小标宋简体", "楷体_GB2312", "黑体",
            "Times New Roman",
        ]
        result = {}

        if os.name == 'nt':
            # Windows: 检查字体目录
            font_dir = os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts')
            for font in fonts_to_check:
                # 常见字体文件名模式
                patterns = [font + ".ttf", font + ".ttc", font + ".otf"]
                found = any(os.path.exists(os.path.join(font_dir, p)) for p in patterns)
                # 也检查变体
                if not found:
                    for alias, standard in FONT_ALIASES.items():
                        if standard == font:
                            patterns = [alias + ".ttf", alias + ".ttc"]
                            if any(os.path.exists(os.path.join(font_dir, p)) for p in patterns):
                                found = True
                                break
                result[font] = found
        else:
            # macOS/Linux: 用 fc-list
            try:
                import subprocess
                output = subprocess.run(['fc-list'], capture_output=True, text=True, timeout=5)
                installed = output.stdout
                for font in fonts_to_check:
                    result[font] = font in installed or normalize_font_name(font) in installed
            except Exception:
                for font in fonts_to_check:
                    result[font] = True  # 无法检测时假设已安装

        self._installed_fonts = result
        return result

    def get_missing_fonts(self) -> list:
        """获取缺失的公文字体列表"""
        if self._installed_fonts is None:
            self.check_installed_fonts()
        return [f for f, installed in self._installed_fonts.items() if not installed]

    def generate_install_hint(self) -> str:
        """生成字体安装提示"""
        missing = self.get_missing_fonts()
        if not missing:
            return "所有标准公文字体均已安装。"

        hint = "以下公文字体未安装，可能影响显示效果：\n"
        for f in missing:
            if f == "方正小标宋简体":
                hint += f"  - {f}：用于公文标题，需从方正官网或内部渠道获取\n"
            elif f == "仿宋_GB2312":
                hint += f"  - {f}：用于公文正文，Windows系统通常自带，可从安装盘获取\n"
            elif f == "楷体_GB2312":
                hint += f"  - {f}：用于二级标题，Windows系统通常自带\n"
            else:
                hint += f"  - {f}\n"
        hint += "\n提示：使用WPS打开可免安装（WPS自带全部公文字体）。"
        return hint
