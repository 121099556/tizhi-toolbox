"""
去AI味模块测试
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine.writing.humanizer import Humanizer, AIPatternDetector


def test_detect_chatbot():
    """测试聊天机器人痕迹检测"""
    detector = AIPatternDetector()
    text = "希望这对您有帮助！当然可以，下面是具体内容。"
    patterns = detector.detect(text)
    codes = [p.code for p, _ in patterns]
    assert "chatbot_artifacts" in codes, f"未检测到聊天机器人痕迹: {codes}"
    print("✅ test_detect_chatbot 通过")


def test_detect_ai_vocabulary():
    """测试AI高频词汇检测"""
    detector = AIPatternDetector()
    text = "此外，这项工作至关重要，我们要深入探讨相关问题。"
    patterns = detector.detect(text)
    codes = [p.code for p, _ in patterns]
    assert "ai_vocabulary" in codes, f"未检测到AI词汇: {codes}"
    print("✅ test_detect_ai_vocabulary 通过")


def test_detect_em_dash():
    """测试破折号过度使用检测"""
    detector = AIPatternDetector()
    text = "这是第一点——这是第二点——这是第三点——这是第四点。"
    patterns = detector.detect(text)
    codes = [p.code for p, _ in patterns]
    assert "em_dash_overuse" in codes, f"未检测到破折号过度使用: {codes}"
    print("✅ test_detect_em_dash 通过")


def test_analyze_scores():
    """测试分析评分"""
    humanizer = Humanizer()
    text = "我单位将办事材料由12项压减至5项，新增线上预审入口，减少群众现场补交材料次数。"
    report = humanizer.analyze(text)
    assert "scores" in report
    assert "total_score" in report
    assert report["total_score"] <= 50
    assert report["total_score"] >= 0
    print(f"✅ test_analyze_scores 通过 (总分: {report['total_score']}/50)")


def test_humanize_basic():
    """测试基础去AI味处理"""
    humanizer = Humanizer()
    text = "希望这对您有帮助！此外，为了实现这一目标，我们将继续努力。"
    result, report = humanizer.humanize(text)
    assert "希望这对您有帮助" not in result
    assert "此外" not in result or "为了实现这一目标" not in result
    print("✅ test_humanize_basic 通过")


def test_suggest_fixes():
    """测试修复建议生成"""
    humanizer = Humanizer()
    text = "希望这对您有帮助！这项工作至关重要。"
    suggestions = humanizer.suggest_fixes(text)
    assert len(suggestions) > 0
    assert all("pattern" in s and "suggestion" in s for s in suggestions)
    print(f"✅ test_suggest_fixes 通过 ({len(suggestions)}条建议)")


def test_clean_text_high_score():
    """测试干净文本高分"""
    humanizer = Humanizer()
    text = "2026年8月，我单位完成12项审批流程优化，平均办理时限由15个工作日压缩至5个工作日。"
    report = humanizer.analyze(text)
    assert report["total_score"] >= 35, f"干净文本得分过低: {report['total_score']}"
    print(f"✅ test_clean_text_high_score 通过 (得分: {report['total_score']}/50)")


if __name__ == "__main__":
    test_detect_chatbot()
    test_detect_ai_vocabulary()
    test_detect_em_dash()
    test_analyze_scores()
    test_humanize_basic()
    test_suggest_fixes()
    test_clean_text_high_score()
    print("\n🎉 所有去AI味测试通过！")
