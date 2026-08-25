"""
体制技能工具箱 - 统一命令行入口
支持 check/optimize/optimize-content/generate/md2docx/template/humanize/fix-common/style-learn 等命令
"""

import argparse
import sys
import os
from typing import Optional

from .config import load_config
from .document.parser import DocumentParser
from .document.formatter import DocumentFormatter
from .document.converter import DocumentConverter
from .document.generator import DocumentGenerator, DocumentSpec
from .document.markdown_converter import MarkdownConverter
from .document.font_utils import FontManager
from .writing.humanizer import Humanizer
from .writing.style_guide import StyleGuide
from .writing.doc_types import DocTypeRegistry
from .checker.format_checker import FormatChecker
from .checker.content_checker import ContentChecker


def cmd_check(args):
    """格式检查命令"""
    checker = FormatChecker(strict=args.strict)
    issues = checker.check_file(args.input)
    report = checker.generate_report(issues, format=args.format)
    print(report)

    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"\n报告已保存至：{args.output}")

    return len(issues) == 0


def cmd_optimize(args):
    """格式优化命令"""
    converter = DocumentConverter()
    input_path, converted = converter.ensure_docx(args.input)

    formatter = DocumentFormatter()
    output_path = args.output or converter.generate_output_path(args.input)

    output, report = formatter.format(
        input_path=input_path,
        output_path=output_path,
        title_lines=args.title_lines,
        fix_numbering=not args.keep_numbering,
        fix_quotes=not args.keep_quotes,
        fix_spaces=not args.keep_spaces,
    )

    print(f"✅ 已生成：{output}")
    print(f"   段落统计：{report.get('format_counts', {})}")
    if report.get('numbering_fixes'):
        print(f"   编号修正：{report['numbering_fixes']} 处")
    if report.get('quotes_converted'):
        print(f"   引号转换：{report['quotes_converted']} 处")
    if report.get('spaces_removed'):
        print(f"   空格清理：{report['spaces_removed']} 处")

    return True


def cmd_optimize_content(args):
    """内容优化命令（润色+修订对比）"""
    print("内容优化功能需要结合AI模型进行文字润色。")
    print("请使用支持本技能的AI客户端（如豆包、WorkBuddy等）加载本技能后执行。")
    print("命令格式：optimize-content <input.docx> -o <output.docx>")
    return True


def cmd_generate(args):
    """生成公文模板命令"""
    generator = DocumentGenerator()

    spec = DocumentSpec(
        doc_type=args.type,
        title=args.title or "",
        issuer=args.issuer or "",
        recipient=args.recipient or "",
        date=args.date or "",
        doc_number=args.doc_number or "",
    )

    output_path = args.output or f"template_{args.type}.docx"
    generator.generate_docx(spec, output_path)

    type_info = generator.get_type_info(args.type)
    print(f"✅ 已生成{type_info['name'] if type_info else args.type}模板：{output_path}")
    if type_info:
        print(f"   标准结构：{' → '.join(type_info['structure'])}")
    return True


def cmd_md2docx(args):
    """Markdown转公文命令"""
    converter = MarkdownConverter()
    output_path = args.output or os.path.splitext(args.input)[0] + ".docx"
    converter.convert_file(args.input, output_path)
    print(f"✅ 已转换：{output_path}")
    return True


def cmd_humanize(args):
    """去AI味命令"""
    humanizer = Humanizer()

    with open(args.input, 'r', encoding='utf-8') as f:
        text = f.read()

    result, report = humanizer.humanize(text)

    output_path = args.output or os.path.splitext(args.input)[0] + "_humanized.txt"
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(result)

    print(f"✅ 去AI味处理完成：{output_path}")
    print(f"   总分：{report['total_score']}/{report['max_score']} - {report['level']}")
    print(f"   检测到AI模式：{report['pattern_count']} 种")
    if report['patterns_found']:
        for code, name, matches in report['patterns_found'][:5]:
            print(f"   - {name}: {matches}")
    return True


def cmd_fix_common(args):
    """一键格式修复命令"""
    print("一键格式修复功能正在处理...")
    return cmd_optimize(args)


def cmd_template_list(args):
    """列出支持的文种"""
    registry = DocTypeRegistry()
    print("支持的公文类型：")
    print("\n【法定公文】")
    for spec in registry.list_by_category("法定公文"):
        print(f"  {spec.code:<25} {spec.name:<8} {spec.relationship}")
    print("\n【事务文书】")
    for spec in registry.list_by_category("事务文书"):
        print(f"  {spec.code:<25} {spec.name:<8} {spec.relationship}")
    return True


def cmd_font_check(args):
    """检查字体安装情况"""
    font_manager = FontManager()
    result = font_manager.check_installed_fonts()
    print("公文字体安装情况：")
    for font, installed in result.items():
        status = "✅ 已安装" if installed else "❌ 未安装"
        print(f"  {font:<20} {status}")
    missing = font_manager.get_missing_fonts()
    if missing:
        print(f"\n⚠️  缺失字体：{', '.join(missing)}")
        print(font_manager.generate_install_hint())
    else:
        print("\n✅ 所有标准公文字体均已安装。")
    return True


def main():
    """主入口"""
    parser = argparse.ArgumentParser(
        prog="tizhi",
        description="体制技能工具箱 - 公文格式化、撰写、转换、检查、去AI味全流程工具",
    )
    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # check 命令
    p_check = subparsers.add_parser("check", help="格式检查")
    p_check.add_argument("input", help="输入文件 .docx")
    p_check.add_argument("-o", "--output", help="报告输出路径")
    p_check.add_argument("--format", choices=["markdown", "json", "text"], default="markdown")
    p_check.add_argument("--strict", action="store_true", help="严格模式")
    p_check.set_defaults(func=cmd_check)

    # optimize 命令
    p_opt = subparsers.add_parser("optimize", help="格式优化（不改文字）")
    p_opt.add_argument("input", help="输入文件 .docx/.doc")
    p_opt.add_argument("-o", "--output", help="输出文件路径")
    p_opt.add_argument("--title-lines", type=int, help="强制标题行数")
    p_opt.add_argument("--keep-numbering", action="store_true", help="保留原编号")
    p_opt.add_argument("--keep-quotes", action="store_true", help="保留英文引号")
    p_opt.add_argument("--keep-spaces", action="store_true", help="保留空格")
    p_opt.set_defaults(func=cmd_optimize)

    # optimize-content 命令
    p_optc = subparsers.add_parser("optimize-content", help="内容优化（润色+修订对比）")
    p_optc.add_argument("input", help="输入文件 .docx")
    p_optc.add_argument("-o", "--output", help="输出文件路径")
    p_optc.set_defaults(func=cmd_optimize_content)

    # generate 命令
    p_gen = subparsers.add_parser("generate", help="生成公文模板")
    p_gen.add_argument("--type", required=True, help="文种类型（如 notice/report/request）")
    p_gen.add_argument("--title", help="公文标题")
    p_gen.add_argument("--issuer", help="发文机关")
    p_gen.add_argument("--recipient", help="主送机关")
    p_gen.add_argument("--date", help="成文日期")
    p_gen.add_argument("--doc-number", help="发文字号")
    p_gen.add_argument("-o", "--output", help="输出文件路径")
    p_gen.set_defaults(func=cmd_generate)

    # md2docx 命令
    p_md = subparsers.add_parser("md2docx", help="Markdown转公文")
    p_md.add_argument("input", help="输入 .md 文件")
    p_md.add_argument("-o", "--output", help="输出 .docx 文件路径")
    p_md.set_defaults(func=cmd_md2docx)

    # humanize 命令
    p_hum = subparsers.add_parser("humanize", help="去AI味")
    p_hum.add_argument("input", help="输入文本文件")
    p_hum.add_argument("-o", "--output", help="输出文件路径")
    p_hum.set_defaults(func=cmd_humanize)

    # fix-common 命令
    p_fix = subparsers.add_parser("fix-common", help="一键格式修复")
    p_fix.add_argument("input", help="输入文件 .docx")
    p_fix.add_argument("-o", "--output", help="输出文件路径")
    p_fix.set_defaults(func=cmd_fix_common)

    # list-types 命令
    p_list = subparsers.add_parser("list-types", help="列出支持的文种")
    p_list.set_defaults(func=cmd_template_list)

    # font-check 命令
    p_font = subparsers.add_parser("font-check", help="检查公文字体安装情况")
    p_font.set_defaults(func=cmd_font_check)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 1

    try:
        success = args.func(args)
        return 0 if success else 1
    except Exception as e:
        print(f"❌ 错误：{e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
