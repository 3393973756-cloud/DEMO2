#!/usr/bin/env python3
"""
测试SQL生成功能的脚本
"""

import requests
import json

# 测试配置
BASE_URL = "http://localhost:8001"
API_BASE = f"{BASE_URL}/api/v1"

def test_sql_generation():
    """测试SQL生成功能"""

    print("🧪 开始测试SQL生成功能...")

    # 测试数据
    test_table = {
        "name": "users",
        "comment": "用户表",
        "columns": [
            {
                "name": "id",
                "data_type": "BIGINT",
                "nullable": False,
                "primary_key": True,
                "auto_increment": True,
                "comment": "用户ID"
            },
            {
                "name": "username",
                "data_type": "VARCHAR",
                "length": 50,
                "nullable": False,
                "primary_key": False,
                "auto_increment": False,
                "comment": "用户名"
            },
            {
                "name": "email",
                "data_type": "VARCHAR",
                "length": 100,
                "nullable": True,
                "primary_key": False,
                "auto_increment": False,
                "comment": "邮箱地址"
            },
            {
                "name": "status",
                "data_type": "TINYINT",
                "nullable": False,
                "primary_key": False,
                "auto_increment": False,
                "default": "1",
                "comment": "用户状态"
            },
            {
                "name": "created_at",
                "data_type": "DATETIME",
                "nullable": False,
                "primary_key": False,
                "auto_increment": False,
                "default": "CURRENT_TIMESTAMP",
                "comment": "创建时间"
            }
        ],
        "indexes": ["email"],
        "foreign_keys": []
    }

    # 测试1: 直接生成SQL
    print("\n1️⃣ 测试直接SQL生成...")
    try:
        response = requests.post(f"{API_BASE}/sql/generate", json={
            "tables": [test_table],
            "db_name": "test_db"
        }, timeout=10)

        if response.status_code == 200:
            result = response.json()
            print("✅ SQL生成成功!")
            print(f"生成了 {len(result.get('tables', []))} 个表")
            print("\n生成的SQL语句:")
            print("-" * 50)
            for sql in result.get('sql_statements', [])[:5]:  # 显示前5条
                print(sql)
            print("-" * 50)
        else:
            print(f"❌ SQL生成失败: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"❌ 请求失败: {e}")

    # 测试2: 从E-R模型生成SQL
    print("\n2️⃣ 测试从E-R模型生成SQL...")
    try:
        er_model = {
            "name": "用户系统",
            "description": "简单的用户管理系统",
            "entities": [
                {
                    "name": "user",
                    "description": "用户信息",
                    "attributes": [
                        {"name": "username", "type": "VARCHAR", "description": "用户名", "required": True},
                        {"name": "email", "type": "VARCHAR", "description": "邮箱地址"},
                        {"name": "age", "type": "INT", "description": "年龄"}
                    ],
                    "primary_key": "id"
                }
            ],
            "relationships": []
        }

        response = requests.post(f"{API_BASE}/sql/generate-from-er", json=er_model, timeout=10)

        if response.status_code == 200:
            result = response.json()
            print("✅ 从E-R模型生成SQL成功!")
            print(f"生成了 {len(result.get('tables', []))} 个表")
            print("\n生成的SQL语句:")
            print("-" * 50)
            for sql in result.get('sql_statements', [])[:3]:  # 显示前3条
                print(sql)
            print("-" * 50)
        else:
            print(f"❌ 从E-R模型生成SQL失败: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"❌ 请求失败: {e}")

    # 测试3: 智能生成SQL
    print("\n3️⃣ 测试智能SQL生成...")
    try:
        response = requests.post(f"{API_BASE}/sql/smart-generate", json={
            "user_description": "我需要一个简单的博客系统，包含用户、文章、评论功能",
            "db_name": "blog_db"
        }, timeout=10)

        if response.status_code == 200:
            result = response.json()
            print("✅ 智能SQL生成成功!")
            print(f"识别了 {len(result.get('extracted_entities', []))} 个实体")
            print(f"生成了 {len(result.get('generated_sql', {}).get('tables', []))} 个表")
            print("\n识别的实体:")
            for entity in result.get('extracted_entities', []):
                print(f"  - {entity['name']}: {entity['description']}")
            print("\n生成的SQL语句:")
            print("-" * 50)
            for sql in result.get('generated_sql', {}).get('sql_statements', [])[:3]:  # 显示前3条
                print(sql)
            print("-" * 50)
        else:
            print(f"❌ 智能SQL生成失败: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"❌ 请求失败: {e}")

    # 测试4: SQL分析和优化
    print("\n4️⃣ 测试SQL分析和优化...")
    test_sql = [
        "CREATE TABLE `users` (`id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '用户ID', `username` VARCHAR(50) NOT NULL COMMENT '用户名', `email` VARCHAR(100) NULL COMMENT '邮箱地址', `password` VARCHAR(255) NOT NULL COMMENT '密码', `status` TINYINT(1) NOT NULL DEFAULT 1 COMMENT '状态', `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间', PRIMARY KEY (`id`)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';"
    ]

    try:
        response = requests.post(f"{API_BASE}/sql/analyze-and-optimize", json={
            "sql_statements": test_sql
        }, timeout=10)

        if response.status_code == 200:
            result = response.json()
            print("✅ SQL分析成功!")
            print(f"统计信息: {result.get('statistics', {})}")

            analysis = result.get('analysis', {})
            if analysis.get('suggestions'):
                print("\n💡 建议:")
                for i, suggestion in enumerate(analysis['suggestions'], 1):
                    print(f"  {i}. {suggestion}")

            if analysis.get('indexes'):
                print("\n🔍 索引建议:")
                for i, index in enumerate(analysis['indexes'], 1):
                    print(f"  {i}. {index}")

            if analysis.get('security_checks'):
                print("\n🔒 安全检查:")
                for i, check in enumerate(analysis['security_checks'], 1):
                    print(f"  {i}. {check}")
        else:
            print(f"❌ SQL分析失败: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"❌ 请求失败: {e}")

def test_connection():
    """测试连接"""
    print("🔗 测试API连接...")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ API连接正常!")
            print(f"服务状态: {response.json()}")
            return True
        else:
            print(f"❌ API连接失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 连接失败: {e}")
        return False

if __name__ == "__main__":
    print("🚀 开始测试WisdomSQL后端功能...")

    # 测试连接
    if test_connection():
        # 测试SQL生成功能
        test_sql_generation()

    print("\n🎉 测试完成!")