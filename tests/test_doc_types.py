"""
文种规范注册表测试
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine.writing.doc_types import DocTypeRegistry, DocTypeSpec


def test_registry_init():
    """测试注册表初始化"""
    registry = DocTypeRegistry()
    all_types = registry.list_all()
    assert len(all_types) >= 20, f"文种数量不足: {len(all_types)}"
    print(f"✅ test_registry_init 通过 (共{len(all_types)}种)")


def test_get_by_code():
    """测试按代码获取"""
    registry = DocTypeRegistry()
    notice = registry.get("notice")
    assert notice is not None
    assert notice.name == "通知"
    assert notice.category == "法定公文"

    report = registry.get("report")
    assert report is not None
    assert report.name == "报告"
    assert "上行" in report.relationship
    print("✅ test_get_by_code 通过")


def test_get_by_name():
    """测试按名称获取"""
    registry = DocTypeRegistry()
    spec = registry.get_by_name("请示")
    assert spec is not None
    assert spec.code == "request"
    print("✅ test_get_by_name 通过")


def test_list_by_category():
    """测试按类别列出"""
    registry = DocTypeRegistry()
    legal = registry.list_by_category("法定公文")
    practical = registry.list_by_category("事务文书")
    assert len(legal) >= 12, f"法定公文数量不足: {len(legal)}"
    assert len(practical) >= 8, f"事务文书数量不足: {len(practical)}"
    print(f"✅ test_list_by_category 通过 (法定{len(legal)}种, 事务{len(practical)}种)")


def test_list_by_relationship():
    """测试按行文关系列出"""
    registry = DocTypeRegistry()
    upward = registry.list_by_relationship("上行")
    downward = registry.list_by_relationship("下行")
    parallel = registry.list_by_relationship("平行")
    assert len(upward) >= 2, f"上行文数量不足: {len(upward)}"
    assert len(downward) >= 5, f"下行文数量不足: {len(downward)}"
    assert len(parallel) >= 1, f"平行文数量不足: {len(parallel)}"
    print(f"✅ test_list_by_relationship 通过 (上行{len(upward)}, 下行{len(downward)}, 平行{len(parallel)})")


def test_request_constraints():
    """测试请示约束"""
    registry = DocTypeRegistry()
    request = registry.get("request")
    assert request is not None
    assert "一文一事" in request.constraints
    assert "一般只送一个主送机关" in request.constraints
    assert request.closing == "妥否，请批示。"
    print("✅ test_request_constraints 通过")


def test_confusion_matrix():
    """测试易混淆点对照"""
    registry = DocTypeRegistry()
    confusions = registry.get_confusion_matrix()
    assert len(confusions) > 0, "未找到易混淆点"
    print(f"✅ test_confusion_matrix 通过 ({len(confusions)}条)")


def test_suggest_type():
    """测试文种推荐"""
    registry = DocTypeRegistry()
    suggestions = registry.suggest_type("上行", "请示")
    assert len(suggestions) > 0
    assert any(s.code == "request" for s in suggestions)
    print("✅ test_suggest_type 通过")


def test_doc_type_spec_structure():
    """测试文种规格结构完整性"""
    registry = DocTypeRegistry()
    for spec in registry.list_all():
        assert spec.code, "文种代码不能为空"
        assert spec.name, "文种名称不能为空"
        assert spec.category, "文种类别不能为空"
        assert spec.relationship, "行文关系不能为空"
        assert len(spec.structure) > 0, f"{spec.name}结构不能为空"
        assert len(spec.key_points) > 0, f"{spec.name}要点不能为空"
    print("✅ test_doc_type_spec_structure 通过")


if __name__ == "__main__":
    test_registry_init()
    test_get_by_code()
    test_get_by_name()
    test_list_by_category()
    test_list_by_relationship()
    test_request_constraints()
    test_confusion_matrix()
    test_suggest_type()
    test_doc_type_spec_structure()
    print("\n🎉 所有文种规范测试通过！")
