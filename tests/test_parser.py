"""
文档解析器测试
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine.document.parser import DocumentParser, ParagraphRole


def test_classify_title():
    """测试标题识别"""
    parser = DocumentParser()
    texts = [
        "XX市人民政府关于开展安全生产专项整治的通知",
        "",
        "各区人民政府，市直各单位：",
        "",
        "为进一步加强安全生产工作，现就开展专项整治有关事项通知如下。",
        "",
        "一、总体要求",
        "",
        "（一）指导思想",
        "",
        "1. 提高认识",
        "",
        "XX市人民政府",
        "2026年8月25日",
    ]
    roles = parser.classify(texts)

    assert roles[0] == ParagraphRole.TITLE, f"标题识别错误: {roles[0]}"
    assert roles[2] == ParagraphRole.SALUTATION, f"称谓识别错误: {roles[2]}"
    assert roles[6] == ParagraphRole.H1, f"一级标题识别错误: {roles[6]}"
    assert roles[8] == ParagraphRole.H2, f"二级标题识别错误: {roles[8]}"
    assert roles[10] == ParagraphRole.H3, f"三级标题识别错误: {roles[10]}"
    assert roles[12] == ParagraphRole.SIGN_UNIT, f"落款单位识别错误: {roles[12]}"
    assert roles[13] == ParagraphRole.SIGN_DATE, f"落款日期识别错误: {roles[13]}"
    print("✅ test_classify_title 通过")


def test_classify_empty():
    """测试空文档"""
    parser = DocumentParser()
    roles = parser.classify([])
    assert roles == []
    print("✅ test_classify_empty 通过")


def test_cn_num():
    """测试中文序号转换"""
    assert DocumentParser.cn_num(1) == "一"
    assert DocumentParser.cn_num(10) == "十"
    assert DocumentParser.cn_num(11) == "十一"
    assert DocumentParser.cn_num(21) == "二十一"
    assert DocumentParser.cn_num(99) == "九十九"
    print("✅ test_cn_num 通过")


def test_is_salutation():
    """测试称谓判断"""
    assert DocumentParser.is_salutation("各位领导：")
    assert DocumentParser.is_salutation("各区人民政府：")
    assert not DocumentParser.is_salutation("这是正文内容。")
    assert not DocumentParser.is_salutation("")
    print("✅ test_is_salutation 通过")


def test_parse_result():
    """测试解析结果"""
    parser = DocumentParser()
    texts = [
        "XX市人民政府关于开展安全生产专项整治的通知",
        "",
        "各区人民政府，市直各单位：",
        "",
        "为进一步加强安全生产工作，现就开展专项整治有关事项通知如下。",
    ]
    result = parser.parse(texts, table_count=0)
    assert len(result.roles) == 5
    assert result.table_count == 0
    assert len(result.title_indices) >= 1
    assert result.title_indices[0] == 0
    summary = result.summary()
    assert "title" in summary
    print("✅ test_parse_result 通过")


def test_h2_number_detection():
    """测试数字分级二级标题识别"""
    parser = DocumentParser()
    texts = [
        "标题",
        "一、一级标题",
        "1.1 这是数字分级二级标题",
        "（二）这是标准二级标题",
    ]
    roles = parser.classify(texts)
    assert roles[2] == ParagraphRole.H2, f"数字分级二级标题识别错误: {roles[2]}"
    assert roles[3] == ParagraphRole.H2, f"标准二级标题识别错误: {roles[3]}"
    print("✅ test_h2_number_detection 通过")


if __name__ == "__main__":
    test_classify_title()
    test_classify_empty()
    test_cn_num()
    test_is_salutation()
    test_parse_result()
    test_h2_number_detection()
    print("\n🎉 所有解析器测试通过！")
