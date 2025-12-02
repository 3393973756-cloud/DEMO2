#!/usr/bin/env python3
"""
增强型SQL生成器测试脚本
测试Claude级别的智能生成功能
"""

import asyncio
import json
import sys
import os

# 添加项目路径
current_dir = os.path.dirname(os.path.abspath(__file__))
backend_dir = os.path.join(current_dir, 'backend')
sys.path.insert(0, backend_dir)

from app.agents.enhanced_sql_generator import EnhancedSQLGenerator


async def test_enhanced_sql_generator():
    """测试增强型SQL生成器"""
    print("🚀 开始测试增强型SQL生成器...")
    print("=" * 80)

    generator = EnhancedSQLGenerator()

    # 测试用例
    test_cases = [
        {
            "name": "复杂电商系统",
            "description": """
            我需要设计一个完整的电商系统，包含用户注册登录、商品分类管理、商品展示、
            购物车、订单管理、支付功能、物流跟踪、用户评价系统、优惠券管理、
            积分系统、库存管理、供应商管理、营销活动管理。用户可以浏览商品、加入购物车、
            下单购买、查看物流、评价商品、使用优惠券、赚取积分，管理员可以管理商品、
            订单、用户、设置促销活动、管理供应商。
            """,
            "expected_complexity": "复杂",
            "expected_domain": "电商"
        },
        {
            "name": "企业人力资源系统",
            "description": """
            构建一个企业人力资源管理系统，包括员工信息管理、部门管理、职位管理、
            权限管理、角色分配、考勤管理、薪资管理、绩效考核、培训管理、审批流程、
            人事变动管理、合同管理。员工可以查看个人信息、提交申请、查看薪资、
            申请培训，管理员管理所有人力资源数据和审批流程，部门经理可以审批下属申请。
            """,
            "expected_complexity": "复杂",
            "expected_domain": "企业管理"
        },
        {
            "name": "医院管理系统",
            "description": """
            开发一个医院管理系统，包含患者信息、医生信息、科室管理、预约挂号、
            病历管理、处方管理、检查记录、手术安排、住院管理、费用管理、医保结算、
            药品管理。患者可以预约挂号、查看病历、支付费用，医生可以查看患者信息、
            开具处方、记录诊断、安排手术，护士管理住院患者。
            """,
            "expected_complexity": "复杂",
            "expected_domain": "医疗"
        },
        {
            "name": "在线教育平台",
            "description": """
            设计一个在线教育平台，包括学生信息、教师信息、课程管理、专业设置、
            班级管理、选课管理、成绩录入、作业管理、考试管理、考勤管理、
            学习进度跟踪、讨论区、资源共享。学生可以选课、查看成绩、提交作业、
            参加考试、查看学习进度，教师可以创建课程、发布作业、批改作业、
            录入成绩，管理员管理整个平台。
            """,
            "expected_complexity": "复杂",
            "expected_domain": "教育"
        }
    ]

    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📋 测试用例 {i}: {test_case['name']}")
        print(f"描述: {test_case['description'][:100]}...")

        try:
            # 分析业务上下文
            print("\n🔍 分析业务上下文...")
            business_context = generator._analyze_business_context(test_case['description'])
            print(f"   业务领域: {business_context.domain}")
            print(f"   系统规模: {business_context.scale}")
            print(f"   复杂程度: {business_context.complexity}")
            print(f"   用户角色: {', '.join(business_context.user_roles)}")
            print(f"   核心流程: {', '.join(business_context.core_workflows)}")

            # 智能实体提取
            print("\n🧠 智能实体识别...")
            entities = generator._intelligent_entity_extraction(test_case['description'], business_context)
            print(f"   识别实体数量: {len(entities)}")
            for entity in entities[:5]:  # 显示前5个实体
                print(f"   - {entity.name}: {entity.description} (属性: {len(entity.attributes)})")

            # 关系推断
            print("\n🔗 智能关系推断...")
            relationships = generator._infer_relationships(entities, test_case['description'], business_context)
            print(f"   推断关系数量: {len(relationships)}")
            for rel in relationships[:3]:  # 显示前3个关系
                print(f"   - {rel.source_entity} -> {rel.target_entity} ({rel.relationship_type})")

            # 生成完整SQL
            print("\n💾 生成增强SQL...")
            database_schema = await generator.analyze_and_generate_sql(
                test_case['description'],
                f"test_db_{i}"
            )

            print(f"   生成表数量: {len(database_schema.tables)}")
            print(f"   SQL语句数量: {len(database_schema.sql_statements)}")

            # 统计信息
            total_columns = sum(len(table.columns) for table in database_schema.tables)
            total_indexes = sum(len(table.indexes) for table in database_schema.tables)
            total_foreign_keys = sum(len(table.foreign_keys) for table in database_schema.tables)

            print(f"   总字段数: {total_columns}")
            print(f"   总索引数: {total_indexes}")
            print(f"   外键约束: {total_foreign_keys}")

            # 验证结果
            success = True
            if business_context.domain != test_case['expected_domain']:
                if business_context.domain == '通用':  # 通用也是可接受的
                    print(f"   ⚠️  领域识别: 通用 (期望: {test_case['expected_domain']})")
                else:
                    print(f"   ❌ 领域识别错误: 实际={business_context.domain}, 期望={test_case['expected_domain']}")
                    success = False

            if len(entities) < 3:
                print(f"   ⚠️  实体识别较少: {len(entities)}")

            if len(database_schema.tables) < 5:
                print(f"   ⚠️  生成的表较少: {len(database_schema.tables)}")

            if success:
                print(f"   ✅ 测试通过")
            else:
                print(f"   ❌ 测试失败")

        except Exception as e:
            print(f"   ❌ 测试异常: {str(e)}")
            import traceback
            traceback.print_exc()

        print("-" * 80)

    print("\n🎯 增强型SQL生成器测试完成!")
    print("\n主要改进:")
    print("✨ 深度语义理解 - 支持复杂业务场景分析")
    print("🧠 智能实体识别 - 基于业务领域知识库")
    print("🔗 上下文关系推断 - 自动识别实体间关系")
    print("📊 完整业务建模 - 生成配置表、中间表、日志表等")
    print("💡 智能优化建议 - 索引优化、性能建议等")
    print("🛡️  业务规则提取 - 自动提取约束和规则")


async def test_individual_components():
    """测试各个组件功能"""
    print("\n🧪 组件功能测试")
    print("=" * 50)

    generator = EnhancedSQLGenerator()

    # 测试业务上下文分析
    print("\n1. 测试业务上下文分析...")
    test_description = "这是一个大型企业级电商系统，支持多用户、复杂审批流程、完整的权限管理"
    context = generator._analyze_business_context(test_description)
    print(f"   领域: {context.domain}")
    print(f"   规模: {context.scale}")
    print(f"   复杂度: {context.complexity}")

    # 测试数据类型推断
    print("\n2. 测试数据类型推断...")
    test_attrs = [
        {'name': 'price', 'type': '', 'description': '商品价格'},
        {'name': 'email', 'type': '', 'description': '用户邮箱'},
        {'name': 'created_at', 'type': '', 'description': '创建时间'},
        {'name': 'content', 'type': '', 'description': '文章内容'},
        {'name': 'is_active', 'type': '', 'description': '是否激活'}
    ]

    for attr in test_attrs:
        data_type = generator._enhanced_type_inference(attr, [])
        length = generator._get_enhanced_column_length(attr, data_type)
        print(f"   {attr['name']}: {data_type.value}{f'({length})' if length else ''}")

    # 测试模式匹配
    print("\n3. 测试实体模式匹配...")
    for domain_name, domain_info in generator.business_domains.items():
        print(f"   {domain_name}领域:")
        print(f"     常见表: {', '.join(domain_info['common_tables'][:3])}...")
        print(f"     复杂度指标: {', '.join(domain_info['complexity_indicators'][:2])}...")

    print("\n✅ 组件测试完成")


if __name__ == "__main__":
    print("🧠 增强型SQL生成器 (Claude级别)")
    print("🎯 目标: 提供接近Claude智能水平的SQL生成能力")
    print("🚀 特性: 深度理解、智能推理、完整建模")
    print()

    asyncio.run(test_enhanced_sql_generator())
    asyncio.run(test_individual_components())