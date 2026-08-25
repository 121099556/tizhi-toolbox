"""
内容检查器测试
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine.checker.content_checker import ContentChecker


def test_check_report_with_request():
    """测试报告夹带请示事项检测"""
    checker = ContentChecker()
    text = "现将工作情况报告如下。以上报告，请予批准。"
    issues = checker.check_text(text, doc_type="report")
    categories = [i.category for i in issues]
    assert "report_with_request" in categories, f"未检测到报告夹带请示: {categories}"
    print("✅ test_check_report_with_request 通过")


def test_check_vague_subject():
    """测试模糊责任主体检测"""
    checker = ContentChecker()
    text = "相关部门要抓好落实，各单位要积极配合。"
    issues = checker.check_text(text)
    categories = [i.category for i in issues]
    assert "vague_subject" in categories, f"未检测到模糊主体: {categories}"
    print("✅ test_check_vague_subject 通过")


def test_check_chatbot_tone():
    """测试聊天机器人语气检测"""
    checker = ContentChecker()
    text = "当然可以，下面是具体内容。希望这对您有帮助！"
    issues = checker.check_text(text)
    categories = [i.category for i in issues]
    assert "chatbot_tone" in categories, f"未检测到聊天机器人语气: {categories}"
    print("✅ test_check_chatbot_tone 通过")


def test_check_ai_slogan():
    """测试AI抽象词汇检测"""
    checker = ContentChecker()
    text = "我们要赋能基层，形成闭环，提质增效。"
    issues = checker.check_text(text)
    categories = [i.category for i in issues]
    assert "ai_slogan" in categories, f"未检测到AI抽象词: {categories}"
    print("✅ test_check_ai_slogan 通过")


def test_check_request_closing():
    """测试请示结语检查"""
    checker = ContentChecker()
    text = "现请示如下。请研究。"
    issues = checker.check_text(text, doc_type="request")
    categories = [i.category for i in issues]
    # 缺少标准结语应被检测
    assert any("请示" in i.category or "规范" in i.category for i in issues), \
        f"未检测到请示结语问题: {categories}"
    print("✅ test_check_request_closing 通过")


def test_check_number_format():
    """测试数字分级编号检测"""
    checker = ContentChecker()
    text = "1.1 第一项内容\n1.2 第二项内容"
    issues = checker.check_text(text)
    categories = [i.category for i in issues]
    assert "数字规范" in categories, f"未检测到数字分级: {categories}"
    print("✅ test_check_number_format 通过")


def test_check_clean_text():
    """测试干净文本无问题"""
    checker = ContentChecker()
    text = "2026年8月，我单位完成12项审批流程优化，平均办理时限由15个工作日压缩至5个工作日。"
    issues = checker.check_text(text)
    # 干净文本应该问题很少（可能有日期格式提示）
    assert len(issues) <= 2, f"干净文本问题过多: {len(issues)}"
    print(f"✅ test_check_clean_text 通过 ({len(issues)}个提示)")


def test_generate_report():
    """测试报告生成"""
    checker = ContentChecker()
    text = "相关部门要抓好落实。希望这对您有帮助！"
    issues = checker.check_text(text)
    report = checker.generate_report(issues, format="markdown")
    assert "# 公文内容检查报告" in report
    assert "总计" in report
    print("✅ test_generate_report 通过")


def test_generate_json_report():
    """测试JSON报告生成"""
    checker = ContentChecker()
    text = "相关部门要抓好落实。"
    issues = checker.check_text(text)
    report = checker.generate_report(issues, format="json")
    import json
    data = json.loads(report)
    assert isinstance(data, list)
    print("✅ test_generate_json_report 通过")


if __name__ == "__main__":
    test_check_report_with_request()
    test_check_vague_subject()
    test_check_chatbot_tone()
    test_check_ai_slogan()
    test_check_request_closing()
    test_check_number_format()
    test_check_clean_text()
    test_generate_report()
    test_generate_json_report()
    print("\n🎉 所有内容检查器测试通过！")
