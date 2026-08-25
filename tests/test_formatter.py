"""
格式化引擎测试
"""

import sys
import os
import tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine.document.formatter import DocumentFormatter
from engine.document.parser import DocumentParser, ParagraphRole


def test_clean_spaces_text():
    """测试空格清理"""
    formatter = DocumentFormatter()

    # 中文与数字之间的空格应删除
    assert formatter.clean_spaces_text("共 23 条") == "共23条"
    # 英文单词之间的空格应保留
    assert formatter.clean_spaces_text("Claude Code") == "Claude Code"
    # 标准编号空格保留
    assert formatter.clean_spaces_text("GB/T 9704") == "GB/T 9704"
    print("✅ test_clean_spaces_text 通过")


def test_plan_numbering():
    """测试编号规范化规划"""
    formatter = DocumentFormatter()
    parser = DocumentParser()

    texts = [
        "标题",
        "一、一级标题",
        "1.1 数字分级二级标题",
        "1.2 另一个数字分级",
        "（三）标准二级标题",
    ]
    roles = parser.classify(texts)
    plan = formatter.plan_numbering(roles, texts)

    # 1.1 应转为（一）
    assert 2 in plan, "1.1 未被规划转换"
    assert "（一）" in plan[2], f"转换结果错误: {plan[2]}"
    # 1.2 应转为（二）
    assert 3 in plan, "1.2 未被规划转换"
    assert "（二）" in plan[3], f"转换结果错误: {plan[3]}"
    # 标准二级标题不应转换
    assert 4 not in plan, "标准二级标题被错误转换"
    print("✅ test_plan_numbering 通过")


def test_plan_l3_promotion():
    """测试三级优先提升"""
    formatter = DocumentFormatter()
    parser = DocumentParser()

    # 没有三级序号直接用四级，应提升
    texts = [
        "标题",
        "一、一级标题",
        "（一）二级标题",
        "（1）直接用了四级",
        "（2）另一个四级",
    ]
    roles = parser.classify(texts)
    plan = formatter.plan_l3_promotion(roles, texts)
    assert len(plan) > 0, "未检测到需要提升的四级序号"
    print("✅ test_plan_l3_promotion 通过")


def test_gap_decide():
    """测试空格去留判断"""
    formatter = DocumentFormatter()

    # 中文-数字：删除空格
    class MockMatch:
        def group(self, n):
            if n == 0:
                return '共 2'
            return '共' if n == 1 else '2'
    result = formatter._gap_decide(MockMatch())
    assert result == '共2', f"中文-数字空格应删除: {result}"

    # 字母-字母：保留空格（返回原始匹配）
    class MockMatch2:
        def group(self, n):
            if n == 0:
                return 'a b'
            return 'a' if n == 1 else 'b'
    result = formatter._gap_decide(MockMatch2())
    assert result == 'a b', f"字母-字母空格应保留: {result}"
    print("✅ test_gap_decide 通过")


def test_format_spec():
    """测试格式规格默认值"""
    formatter = DocumentFormatter()
    assert formatter.spec["page_width_cm"] == 21.0
    assert formatter.spec["page_height_cm"] == 29.7
    assert formatter.spec["margin_top_cm"] == 3.7
    assert formatter.spec["line_spacing_mult"] == 1.25
    assert formatter.spec["first_line_indent_chars"] == 2
    print("✅ test_format_spec 通过")


def test_custom_spec():
    """测试自定义格式规格"""
    custom_spec = {"margin_top_cm": 4.0, "line_spacing_mult": 1.5}
    formatter = DocumentFormatter(spec=custom_spec)
    assert formatter.spec["margin_top_cm"] == 4.0
    assert formatter.spec["line_spacing_mult"] == 1.5
    # 未自定义的保持默认
    assert formatter.spec["page_width_cm"] == 21.0
    print("✅ test_custom_spec 通过")


if __name__ == "__main__":
    test_clean_spaces_text()
    test_plan_numbering()
    test_plan_l3_promotion()
    test_gap_decide()
    test_format_spec()
    test_custom_spec()
    print("\n🎉 所有格式化引擎测试通过！")
