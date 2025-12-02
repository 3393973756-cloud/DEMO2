"""
统一SQL生成器测试脚本
Test Script for Unified SQL Generator

测试修复后的SQL生成功能
"""

import asyncio
import sys
import os
import json
import requests
from datetime import datetime

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 基础配置
BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api/v1"

class SQLGeneratorTester:
    def __init__(self):
        self.base_url = BASE_URL
        self.api_base = API_BASE
        self.session = requests.Session()

    def test_connection(self):
        """测试服务器连接"""
        print("[CONN] 测试服务器连接...")
        try:
            response = requests.get(f"{self.base_url}/health")
            if response.status_code == 200:
                print("[OK] 服务器连接成功")
                print(f"   响应: {response.json()}")
                return True
            else:
                print(f"[FAIL] 服务器连接失败: {response.status_code}")
                return False
        except requests.exceptions.ConnectionError:
            print("[FAIL] 无法连接到服务器，请确保后端服务正在运行")
            return False
        except Exception as e:
            print(f"[ERROR] 连接测试出错: {str(e)}")
            return False

    def test_basic_sql_generation(self):
        """测试基础SQL生成功能"""
        print("\n[SQL] 测试基础SQL生成...")

        # 构建测试数据
        test_request = {
            "tables": [
                {
                    "name": "users",
                    "comment": "用户信息表",
                    "columns": [
                        {
                            "name": "id",
                            "data_type": "BIGINT",
                            "nullable": False,
                            "primary_key": True,
                            "auto_increment": True,
                            "comment": "用户唯一标识"
                        },
                        {
                            "name": "username",
                            "data_type": "VARCHAR",
                            "length": 50,
                            "nullable": False,
                            "comment": "用户名"
                        },
                        {
                            "name": "email",
                            "data_type": "VARCHAR",
                            "length": 100,
                            "nullable": False,
                            "comment": "邮箱地址"
                        },
                        {
                            "name": "created_at",
                            "data_type": "DATETIME",
                            "nullable": False,
                            "comment": "创建时间"
                        }
                    ],
                    "indexes": ["username", "email"],
                    "foreign_keys": []
                }
            ],
            "db_name": "test_database",
            "db_type": "mysql"
        }

        try:
            response = self.session.post(
                f"{self.api_base}/sql/generate",
                json=test_request,
                headers={"Content-Type": "application/json"}
            )

            if response.status_code == 200:
                result = response.json()
                print("[OK] 基础SQL生成成功")
                print(f"   数据库: {result['name']}")
                print(f"   表数量: {len(result['tables'])}")
                print(f"   SQL语句数量: {len(result['sql_statements'])}")

                # 显示生成的SQL
                print("\n[SQL] 生成的SQL语句:")
                for i, sql in enumerate(result['sql_statements'], 1):
                    print(f"   {i}. {sql}")

                return True
            else:
                error_data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
                print(f"[FAIL] 基础SQL生成失败: {response.status_code}")
                print(f"   错误信息: {error_data}")
                return False

        except Exception as e:
            print(f"[ERROR] 基础SQL生成测试出错: {str(e)}")
            return False

    def test_smart_sql_generation(self):
        """测试智能SQL生成功能"""
        print("\n🤖 测试智能SQL生成...")

        test_request = {
            "user_description": "我需要一个电商系统，包含用户管理、商品管理和订单管理功能。用户可以注册登录，商品有名称、价格、库存，订单包含用户ID、商品信息、数量和总价。",
            "db_name": "ecommerce_db",
            "db_type": "mysql"
        }

        try:
            response = self.session.post(
                f"{self.api_base}/sql/smart-generate",
                json=test_request,
                headers={"Content-Type": "application/json"}
            )

            if response.status_code == 200:
                result = response.json()
                print("✅ 智能SQL生成成功")
                print(f"   数据库: {result['name']}")
                print(f"   表数量: {len(result['tables'])}")
                print(f"   SQL语句数量: {len(result['sql_statements'])}")

                # 显示生成的表信息
                print("\n📊 生成的表结构:")
                for table in result['tables']:
                    print(f"   表: {table['name']} - {table.get('comment', '')}")
                    for col in table['columns']:
                        print(f"     - {col['name']}: {col['data_type']} {col.get('comment', '')}")

                # 显示部分SQL语句
                print("\n📄 生成的SQL语句 (前3个):")
                for i, sql in enumerate(result['sql_statements'][:3], 1):
                    print(f"   {i}. {sql[:100]}...")

                return True
            else:
                error_data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
                print(f"❌ 智能SQL生成失败: {response.status_code}")
                print(f"   错误信息: {error_data}")
                return False

        except Exception as e:
            print(f"❌ 智能SQL生成测试出错: {str(e)}")
            return False

    def test_validation(self):
        """测试表结构验证功能"""
        print("\n✅ 测试表结构验证...")

        # 测试有效表结构
        valid_request = {
            "tables": [
                {
                    "name": "test_table",
                    "comment": "测试表",
                    "columns": [
                        {
                            "name": "id",
                            "data_type": "INT",
                            "nullable": False,
                            "primary_key": True,
                            "auto_increment": True,
                            "comment": "主键"
                        }
                    ],
                    "indexes": [],
                    "foreign_keys": []
                }
            ],
            "db_name": "test_validation",
            "db_type": "mysql"
        }

        try:
            response = self.session.post(
                f"{self.api_base}/sql/validate",
                json=valid_request,
                headers={"Content-Type": "application/json"}
            )

            if response.status_code == 200:
                result = response.json()
                if result['valid']:
                    print("✅ 有效表结构验证通过")
                    return True
                else:
                    print(f"❌ 有效表结构验证失败: {result['message']}")
                    return False
            else:
                print(f"❌ 验证请求失败: {response.status_code}")
                return False

        except Exception as e:
            print(f"❌ 验证测试出错: {str(e)}")
            return False

    def test_data_types(self):
        """测试数据类型获取功能"""
        print("\n📋 测试数据类型获取...")

        try:
            response = self.session.get(f"{self.api_base}/sql/data-types?db_type=mysql")

            if response.status_code == 200:
                result = response.json()
                print(f"✅ 数据类型获取成功")
                print(f"   数据库类型: {result['db_type']}")
                print(f"   支持的数据类型: {', '.join(result['data_types'])}")
                return True
            else:
                print(f"❌ 数据类型获取失败: {response.status_code}")
                return False

        except Exception as e:
            print(f"❌ 数据类型测试出错: {str(e)}")
            return False

    def test_error_handling(self):
        """测试错误处理"""
        print("\n⚠️  测试错误处理...")

        # 测试空表列表
        invalid_request = {
            "tables": [],
            "db_name": "test_error",
            "db_type": "mysql"
        }

        try:
            response = self.session.post(
                f"{self.api_base}/sql/generate",
                json=invalid_request,
                headers={"Content-Type": "application/json"}
            )

            if response.status_code == 400:
                error_data = response.json()
                print("✅ 空表列表错误处理正确")
                print(f"   错误信息: {error_data['detail']}")
                return True
            else:
                print(f"❌ 错误处理不符合预期: {response.status_code}")
                return False

        except Exception as e:
            print(f"❌ 错误处理测试出错: {str(e)}")
            return False

    def run_all_tests(self):
        """运行所有测试"""
        print("🚀 开始SQL生成器测试")
        print("=" * 50)

        test_results = []

        # 运行各项测试
        test_results.append(self.test_connection())
        test_results.append(self.test_basic_sql_generation())
        test_results.append(self.test_smart_sql_generation())
        test_results.append(self.test_validation())
        test_results.append(self.test_data_types())
        test_results.append(self.test_error_handling())

        # 统计结果
        passed = sum(test_results)
        total = len(test_results)

        print("\n" + "=" * 50)
        print("📊 测试结果统计")
        print(f"   通过: {passed}/{total}")
        print(f"   成功率: {(passed/total*100):.1f}%")

        if passed == total:
            print("🎉 所有测试通过！SQL生成器修复成功！")
        else:
            print("⚠️  部分测试失败，需要进一步检查")

        return passed == total

def main():
    """主函数"""
    print("WisdomSQL 统一SQL生成器测试工具")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    tester = SQLGeneratorTester()
    success = tester.run_all_tests()

    return 0 if success else 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)