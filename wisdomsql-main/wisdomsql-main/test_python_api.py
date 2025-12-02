#!/usr/bin/env python3
"""
测试Python代码生成API
"""

import requests
import json

def test_python_generation():
    url = "http://localhost:8001/api/v1/python/generate"

    # 测试数据
    database_schema = {
        "name": "test_app",
        "description": "测试应用数据库",
        "tables": [
            {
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
                        "comment": "用户名"
                    },
                    {
                        "name": "email",
                        "data_type": "VARCHAR",
                        "length": 120,
                        "nullable": True,
                        "comment": "邮箱地址"
                    },
                    {
                        "name": "created_at",
                        "data_type": "DATETIME",
                        "nullable": False,
                        "comment": "创建时间"
                    }
                ],
                "indexes": [],
                "foreign_keys": []
            },
            {
                "name": "posts",
                "comment": "文章表",
                "columns": [
                    {
                        "name": "id",
                        "data_type": "BIGINT",
                        "nullable": False,
                        "primary_key": True,
                        "auto_increment": True,
                        "comment": "文章ID"
                    },
                    {
                        "name": "title",
                        "data_type": "VARCHAR",
                        "length": 200,
                        "nullable": False,
                        "comment": "标题"
                    },
                    {
                        "name": "content",
                        "data_type": "TEXT",
                        "nullable": True,
                        "comment": "内容"
                    },
                    {
                        "name": "author_id",
                        "data_type": "BIGINT",
                        "nullable": False,
                        "comment": "作者ID"
                    }
                ],
                "indexes": [],
                "foreign_keys": []
            }
        ],
        "sql_statements": []
    }

    options = {
        "include_models": True,
        "include_api": True,
        "include_crud": True,
        "include_web_ui": True,
        "framework": "fastapi"
    }

    try:
        print("正在发送Python代码生成请求...")
        response = requests.post(
            url,
            json={"database_schema": database_schema, "options": options},
            headers={"Content-Type": "application/json"},
            timeout=30
        )

        print(f"响应状态码: {response.status_code}")
        print(f"响应头: {response.headers}")

        if response.status_code == 200:
            data = response.json()
            print("SUCCESS: Python代码生成成功!")

            if data.get("success"):
                print(f"生成统计:")
                print(f"   - SQLAlchemy 模型: {len(data['code']['models'])} 字符")
                print(f"   - API 路由: {len(data['code']['api'])} 字符")
                print(f"   - CRUD 操作: {len(data['code']['crud'])} 字符")
                print(f"   - 主程序: {len(data['code']['main'])} 字符")
                print(f"   - 依赖文件: {len(data['code']['requirements'])} 字符")

                print(f"\n项目结构:")
                print(json.dumps(data.get('structure', {}), indent=2, ensure_ascii=False))

                print(f"\n运行说明:")
                for i, instruction in enumerate(data.get('instructions', []), 1):
                    print(f"   {i}. {instruction}")

                print(f"\n示例生成的模型代码片段:")
                models_preview = data['code']['models'][:300] + "..." if len(data['code']['models']) > 300 else data['code']['models']
                print(models_preview)

                return True
            else:
                print(f"ERROR: 生成失败: {data}")
                return False
        else:
            print(f"ERROR: 请求失败: {response.status_code}")
            print(f"响应内容: {response.text}")
            return False

    except requests.exceptions.RequestException as e:
        print(f"ERROR: 网络请求异常: {e}")
        return False
    except json.JSONDecodeError as e:
        print(f"ERROR: JSON解析异常: {e}")
        return False
    except Exception as e:
        print(f"ERROR: 未知异常: {e}")
        return False

if __name__ == "__main__":
    print("开始测试Python代码生成API...")
    success = test_python_generation()

    if success:
        print("\n测试完成 - Python代码生成功能正常!")
    else:
        print("\n测试失败 - 请检查后端服务状态")