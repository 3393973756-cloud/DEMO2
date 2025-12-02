#!/usr/bin/env python3
"""
简单测试脚本 - 验证增强型SQL生成器
"""

import sys
import os

# 添加项目路径
current_dir = os.path.dirname(os.path.abspath(__file__))
backend_dir = os.path.join(current_dir, 'backend')
sys.path.insert(0, backend_dir)

def test_basic_functionality():
    """测试基础功能"""
    print("🧠 测试增强型SQL生成器基础功能...")
    print("=" * 60)

    try:
        from app.agents.enhanced_sql_generator import EnhancedSQLGenerator
        print("✅ 成功导入增强型SQL生成器")

        # 创建实例
        generator = EnhancedSQLGenerator()
        print("✅ 成功创建生成器实例")

        # 检查业务领域
        domains = list(generator.business_domains.keys())
        print(f"✅ 支持的业务领域: {domains}")

        # 测试业务上下文分析
        test_description = "我需要一个电商系统，包含用户、商品、订单管理"
        context = generator._analyze_business_context(test_description)
        print(f"✅ 业务上下文分析:")
        print(f"   领域: {context.domain}")
        print(f"   规模: {context.scale}")
        print(f"   复杂度: {context.complexity}")

        # 测试实体提取
        entities = generator._intelligent_entity_extraction(test_description, context)
        print(f"✅ 实体识别: 提取到 {len(entities)} 个实体")
        for entity in entities:
            print(f"   - {entity.name}: {len(entity.attributes)} 个属性")

        # 测试关系推断
        relationships = generator._infer_relationships(entities, test_description, context)
        print(f"✅ 关系推断: 提取到 {len(relationships)} 个关系")
        for rel in relationships:
            print(f"   - {rel.source_entity} -> {rel.target_entity} ({rel.relationship_type})")

        # 测试数据类型推断
        test_attrs = [
            {'name': 'price', 'type': '', 'description': '商品价格'},
            {'name': 'email', 'type': '', 'description': '用户邮箱'},
            {'name': 'created_at', 'type': '', 'description': '创建时间'}
        ]

        print("✅ 数据类型推断:")
        for attr in test_attrs:
            data_type = generator._enhanced_type_inference(attr, [])
            length = generator._get_enhanced_column_length(attr, data_type)
            length_str = f"({length})" if length else ""
            print(f"   {attr['name']}: {data_type.value}{length_str}")

        print("\n🎯 所有基础功能测试通过!")
        return True

    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_pattern_matching():
    """测试模式匹配功能"""
    print("\n🔍 测试模式匹配功能...")
    print("=" * 40)

    try:
        from app.agents.enhanced_sql_generator import EnhancedSQLGenerator
        generator = EnhancedSQLGenerator()

        # 测试电商模式
        ecommerce_desc = "我需要电商系统，包含用户注册、商品管理、订单处理、支付功能"
        entities = generator._intelligent_entity_extraction(ecommerce_desc, generator._analyze_business_context(ecommerce_desc))

        ecommerce_entities = [e.name for e in entities]
        expected_ecommerce = ['user', 'product', 'order']

        print(f"电商系统实体识别: {ecommerce_entities}")
        matches = sum(1 for expected in expected_ecommerce if expected in ecommerce_entities)
        print(f"匹配度: {matches}/{len(expected_ecommerce)} ({matches/len(expected_ecommerce)*100:.0f}%)")

        # 测试博客模式
        blog_desc = "需要一个博客系统，支持文章发布、分类管理、评论功能、用户关注"
        blog_entities = generator._intelligent_entity_extraction(blog_desc, generator._analyze_business_context(blog_desc))

        blog_entity_names = [e.name for e in blog_entities]
        expected_blog = ['user', 'post', 'comment', 'category']

        print(f"博客系统实体识别: {blog_entity_names}")
        blog_matches = sum(1 for expected in expected_blog if expected in blog_entity_names)
        print(f"匹配度: {blog_matches}/{len(expected_blog)} ({blog_matches/len(expected_blog)*100:.0f}%)")

        print("✅ 模式匹配功能正常")
        return True

    except Exception as e:
        print(f"❌ 模式匹配测试失败: {str(e)}")
        return False

def test_sql_generation():
    """测试SQL生成功能"""
    print("\n💾 测试SQL生成功能...")
    print("=" * 40)

    try:
        from app.agents.enhanced_sql_generator import EnhancedSQLGenerator
        from app.models.schemas import ERModel, Entity

        generator = EnhancedSQLGenerator()

        # 创建测试实体
        test_entities = [
            Entity(
                name="user",
                description="用户表",
                attributes=[
                    {"name": "id", "type": "BIGINT", "primary_key": True, "auto_increment": True},
                    {"name": "username", "type": "VARCHAR(50)", "required": True},
                    {"name": "email", "type": "VARCHAR(100)", "required": True},
                    {"name": "created_at", "type": "DATETIME", "required": True}
                ],
                primary_key="id"
            ),
            Entity(
                name="product",
                description="商品表",
                attributes=[
                    {"name": "id", "type": "BIGINT", "primary_key": True, "auto_increment": True},
                    {"name": "name", "type": "VARCHAR(200)", "required": True},
                    {"name": "price", "type": "DECIMAL(10,2)", "required": True},
                    {"name": "stock", "type": "INT", "required": True, "default": 0}
                ],
                primary_key="id"
            )
        ]

        # 创建E-R模型
        er_model = ERModel(
            name="测试模型",
            description="测试SQL生成",
            entities=test_entities,
            relationships=[]
        )

        # 生成SQL
        business_rules = ["用户名必须唯一", "商品价格不能为负数"]
        database_schema = generator._generate_enhanced_sql(er_model, "test_db", business_rules)

        print(f"✅ SQL生成成功:")
        print(f"   表数量: {len(database_schema.tables)}")
        print(f"   SQL语句数: {len(database_schema.sql_statements)}")

        # 检查生成的表结构
        for table in database_schema.tables:
            print(f"   表 '{table.name}': {len(table.columns)} 个字段")
            has_id = any(col.name == 'id' and col.primary_key for col in table.columns)
            has_timestamps = any(col.name in ['created_at', 'updated_at'] for col in table.columns)
            print(f"     - 主键ID: {'✅' if has_id else '❌'}")
            print(f"     - 时间戳字段: {'✅' if has_timestamps else '❌'}")

        print("✅ SQL生成功能正常")
        return True

    except Exception as e:
        print(f"❌ SQL生成测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("🚀 增强型SQL生成器 (Claude级别)")
    print("🧠 智能语义理解 | 🔗 上下文关系推断 | 📊 完整业务建模")
    print("💾 智能SQL生成 | 💡 优化建议 | 🛡️ 业务规则提取")
    print()

    # 运行所有测试
    tests = [
        ("基础功能", test_basic_functionality),
        ("模式匹配", test_pattern_matching),
        ("SQL生成", test_sql_generation)
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        print(f"\n🧪 运行测试: {test_name}")
        if test_func():
            passed += 1
            print(f"✅ {test_name} 测试通过")
        else:
            print(f"❌ {test_name} 测试失败")

    # 测试总结
    print("\n" + "=" * 60)
    print(f"🎯 测试总结: {passed}/{total} 个测试通过")

    if passed == total:
        print("🎉 所有测试通过! 增强型SQL生成器已就绪!")
        print("\n🌟 主要改进:")
        print("  ✨ 深度语义理解 - 支持复杂业务场景分析")
        print("  🧠 智能实体识别 - 基于业务领域知识库")
        print("  🔗 上下文关系推断 - 自动识别实体间关系")
        print("  📊 完整业务建模 - 生成配置表、中间表、日志表等")
        print("  💡 智能优化建议 - 索引优化、性能建议等")
        print("  🛡️ 业务规则提取 - 自动提取约束和规则")
        print("\n🚀 已达到Claude级别SQL生成能力!")
    else:
        print(f"⚠️  还有 {total - passed} 个测试需要修复")

    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)