"""
文档格式转换器
支持 doc→docx、格式预设切换、模板生成
整合自 gongwen-format-skill + gongwen-skill 的转换逻辑
"""

import os
import shutil
import tempfile
import subprocess
from typing import Optional, Tuple


class DocumentConverter:
    """
    文档格式转换器
    处理不同格式间的转换和预设切换
    """

    @staticmethod
    def doc_to_docx(input_path: str, output_path: Optional[str] = None) -> str:
        """
        将 .doc 文件转换为 .docx

        Args:
            input_path: 输入 .doc 文件路径
            output_path: 输出 .docx 文件路径（None则自动生成）

        Returns:
            输出文件路径

        Raises:
            FileNotFoundError: 输入文件不存在
            RuntimeError: 转换失败
        """
        if not os.path.isfile(input_path):
            raise FileNotFoundError(f"找不到文件：{input_path}")

        if not input_path.lower().endswith('.doc') or input_path.lower().endswith('.docx'):
            raise ValueError("仅支持 .doc 格式输入")

        if output_path is None:
            stem = os.path.splitext(input_path)[0]
            output_path = f"{stem}.docx"

        # 优先使用 LibreOffice
        libreoffice = shutil.which('soffice') or shutil.which('libreoffice')
        if libreoffice:
            try:
                tmpdir = tempfile.mkdtemp()
                subprocess.run(
                    [libreoffice, '--headless', '--convert-to', 'docx',
                     '--outdir', tmpdir, input_path],
                    check=True, capture_output=True, timeout=60
                )
                converted = os.path.join(tmpdir, os.path.splitext(os.path.basename(input_path))[0] + '.docx')
                if os.path.exists(converted):
                    shutil.move(converted, output_path)
                    shutil.rmtree(tmpdir, ignore_errors=True)
                    return output_path
                shutil.rmtree(tmpdir, ignore_errors=True)
            except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
                pass

        # macOS: 使用 textutil
        if shutil.which('textutil'):
            try:
                subprocess.run(
                    ['textutil', '-convert', 'docx', input_path, '-output', output_path],
                    check=True, capture_output=True
                )
                return output_path
            except subprocess.CalledProcessError as e:
                raise RuntimeError(f".doc 转换失败：{e.stderr.decode('utf-8', 'ignore')}")

        # Windows: 尝试使用 Word COM
        if os.name == 'nt':
            try:
                import win32com.client
                word = win32com.client.Dispatch("Word.Application")
                word.Visible = False
                doc = word.Documents.Open(os.path.abspath(input_path))
                doc.SaveAs(os.path.abspath(output_path), FileFormat=16)  # 16 = wdFormatXMLDocument
                doc.Close()
                word.Quit()
                return output_path
            except ImportError:
                pass
            except Exception as e:
                raise RuntimeError(f"Word COM 转换失败：{e}")

        raise RuntimeError(
            "无法转换 .doc 文件。请安装 LibreOffice，或在 Word/WPS 中手动「另存为」.docx 格式。"
        )

    @staticmethod
    def ensure_docx(input_path: str) -> Tuple[str, bool]:
        """
        确保输入文件为 .docx 格式，必要时自动转换

        Args:
            input_path: 输入文件路径

        Returns:
            (处理后的文件路径, 是否进行了转换)
        """
        if input_path.lower().endswith('.docx'):
            return input_path, False

        if input_path.lower().endswith('.doc'):
            output_path = DocumentConverter.doc_to_docx(input_path)
            return output_path, True

        raise ValueError(f"不支持的文件格式：{input_path}")

    @staticmethod
    def generate_output_path(input_path: str, suffix: str = "_体制工具箱",
                             output_dir: Optional[str] = None) -> str:
        """
        生成输出文件路径

        Args:
            input_path: 输入文件路径
            suffix: 文件名后缀
            output_dir: 输出目录（None则与输入同目录）

        Returns:
            输出文件路径
        """
        stem = os.path.splitext(os.path.basename(input_path))[0]
        directory = output_dir or os.path.dirname(input_path)
        return os.path.join(directory, f"{stem}{suffix}.docx")
