#!/usr/bin/env python3
"""
Python代码生成功能完整演示
"""

import requests
import json
import os
from datetime import datetime

def demo_complete_workflow():
    """演示完整的工作流程"""
    base_url = "http://localhost:8001"

    print("=" * 60)
    print("🚀 WisdomSQL Python代码生成功能演示")
    print("=" * 60)

    # 步骤1: 设计数据库
    print("\n📝 步骤1: 设计数据库结构")
    print("-" * 30)

    database_design = {
        "name": "blog_system",
        "description": "博客管理系统",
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
                        "length": 100,
                        "nullable": True,
                        "comment": "邮箱地址"
                    },
                    {
                        "name": "password_hash",
                        "data_type": "VARCHAR",
                        "length": 255,
                        "nullable": False,
                        "comment": "密码哈希"
                    },
                    {
                        "name": "created_at",
                        "data_type": "DATETIME",
                        "nullable": False,
                        "default": "CURRENT_TIMESTAMP",
                        "comment": "创建时间"
                    }
                ],
                "indexes": ["email", "username"],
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
                        "comment": "文章标题"
                    },
                    {
                        "name": "content",
                        "data_type": "TEXT",
                        "nullable": True,
                        "comment": "文章内容"
                    },
                    {
                        "name": "author_id",
                        "data_type": "BIGINT",
                        "nullable": False,
                        "comment": "作者ID"
                    },
                    {
                        "name": "status",
                        "data_type": "TINYINT",
                        "nullable": False,
                        "default": "1",
                        "comment": "状态 (1:发布, 0:草稿)"
                    },
                    {
                        "name": "created_at",
                        "data_type": "DATETIME",
                        "nullable": False,
                        "default": "CURRENT_TIMESTAMP",
                        "comment": "创建时间"
                    }
                ],
                "indexes": ["author_id", "status"],
                "foreign_keys": ["author_id"]
            },
            {
                "name": "comments",
                "comment": "评论表",
                "columns": [
                    {
                        "name": "id",
                        "data_type": "BIGINT",
                        "nullable": False,
                        "primary_key": True,
                        "auto_increment": True,
                        "comment": "评论ID"
                    },
                    {
                        "name": "content",
                        "data_type": "TEXT",
                        "nullable": False,
                        "comment": "评论内容"
                    },
                    {
                        "name": "post_id",
                        "data_type": "BIGINT",
                        "nullable": False,
                        "comment": "文章ID"
                    },
                    {
                        "name": "user_id",
                        "data_type": "BIGINT",
                        "nullable": False,
                        "comment": "用户ID"
                    },
                    {
                        "name": "created_at",
                        "data_type": "DATETIME",
                        "nullable": False,
                        "default": "CURRENT_TIMESTAMP",
                        "comment": "创建时间"
                    }
                ],
                "indexes": ["post_id", "user_id"],
                "foreign_keys": ["post_id", "user_id"]
            }
        ],
        "sql_statements": []
    }

    print(f"✅ 设计完成: {len(database_design['tables'])} 个表")
    for table in database_design['tables']:
        print(f"   - {table['name']}: {table['comment']} ({len(table['columns'])} 个字段)")

    # 步骤2: 生成Python代码
    print("\n🐍 步骤2: 生成Python应用代码")
    print("-" * 30)

    try:
        response = requests.post(f"{base_url}/api/v1/python/generate", json={
            "database_schema": database_design,
            "options": {
                "include_models": True,
                "include_api": True,
                "include_crud": True,
                "include_web_ui": True,
                "include_tests": True,
                "include_docker": True
            }
        }, timeout=30)

        if response.status_code != 200:
            print(f"❌ 生成失败: {response.status_code}")
            print(response.text)
            return False

        result = response.json()
        print("✅ Python代码生成成功!")

        # 显示统计信息
        stats = result.get('statistics', {})
        print(f"📊 生成统计:")
        print(f"   - 数据表: {stats.get('tables_count', 0)} 个")
        print(f"   - 模型类: {stats.get('models_count', 0)} 个")
        print(f"   - API接口: {stats.get('api_endpoints', 0)} 个")
        print(f"   - 生成文件: {stats.get('generated_files', 0)} 个")

        # 步骤3: 展示生成的代码
        print("\n📄 步骤3: 生成的代码示例")
        print("-" * 30)

        code = result.get('code', {})

        # 显示模型代码
        if code.get('models'):
            print("🏗️ SQLAlchemy 模型:")
            models_sample = code['models'][:500] + "..." if len(code['models']) > 500 else code['models']
            print(models_sample)
            print()

        # 显示API代码
        if code.get('api'):
            print("🚀 FastAPI 路由:")
            api_sample = code['api'][:300] + "..." if len(code['api']) > 300 else code['api']
            print(api_sample)
            print()

        # 显示依赖文件
        if code.get('requirements'):
            print("📦 Requirements.txt:")
            print(code['requirements'])
            print()

        # 步骤4: 保存生成的代码
        print("\n💾 步骤4: 保存生成的项目")
        print("-" * 30)

        # 创建项目目录
        project_dir = "generated_blog_app"
        if not os.path.exists(project_dir):
            os.makedirs(project_dir)
            print(f"✅ 创建项目目录: {project_dir}")

        # 保存各个文件
        saved_files = []

        # 保存主文件
        if code.get('main'):
            main_file = os.path.join(project_dir, "main.py")
            with open(main_file, 'w', encoding='utf-8') as f:
                f.write(code['main'])
            saved_files.append("main.py")

        # 保存模型文件
        if code.get('models'):
            app_dir = os.path.join(project_dir, "app")
            if not os.path.exists(app_dir):
                os.makedirs(app_dir)

            models_file = os.path.join(app_dir, "models.py")
            with open(models_file, 'w', encoding='utf-8') as f:
                f.write(code['models'])
            saved_files.append("app/models.py")

        # 保存API文件
        if code.get('api'):
            api_dir = os.path.join(app_dir, "api")
            if not os.path.exists(api_dir):
                os.makedirs(api_dir)

            api_file = os.path.join(api_dir, "routes.py")
            with open(api_file, 'w', encoding='utf-8') as f:
                f.write(code['api'])
            saved_files.append("app/api/routes.py")

            # 创建api/__init__.py
            init_file = os.path.join(api_dir, "__init__.py")
            with open(init_file, 'w', encoding='utf-8') as f:
                f.write('from .routes import router\n')
            saved_files.append("app/api/__init__.py")

        # 保存数据库配置
        if code.get('database'):
            db_file = os.path.join(app_dir, "database.py")
            with open(db_file, 'w', encoding='utf-8') as f:
                f.write(code['database'])
            saved_files.append("app/database.py")

        # 保存schemas
        if code.get('schemas'):
            schemas_file = os.path.join(app_dir, "schemas.py")
            with open(schemas_file, 'w', encoding='utf-8') as f:
                f.write(code['schemas'])
            saved_files.append("app/schemas.py")

        # 保存requirements.txt
        if code.get('requirements'):
            req_file = os.path.join(project_dir, "requirements.txt")
            with open(req_file, 'w', encoding='utf-8') as f:
                f.write(code['requirements'])
            saved_files.append("requirements.txt")

        # 保存.env示例
        if code.get('env_example'):
            env_file = os.path.join(project_dir, ".env.example")
            with open(env_file, 'w', encoding='utf-8') as f:
                f.write(code['env_example'])
            saved_files.append(".env.example")

        # 保存Docker配置
        if code.get('docker') and isinstance(code['docker'], dict):
            docker_file = os.path.join(project_dir, "Dockerfile")
            with open(docker_file, 'w', encoding='utf-8') as f:
                f.write(code['docker']['Dockerfile'])
            saved_files.append("Dockerfile")

            compose_file = os.path.join(project_dir, "docker-compose.yml")
            with open(compose_file, 'w', encoding='utf-8') as f:
                f.write(code['docker']['docker-compose.yml'])
            saved_files.append("docker-compose.yml")

        # 保存运行说明
        instructions = result.get('instructions', [])
        if instructions:
            readme_file = os.path.join(project_dir, "README.md")
            with open(readme_file, 'w', encoding='utf-8') as f:
                f.write("# 生成的博客系统\n\n")
                f.write("## 运行说明\n\n")
                for i, instruction in enumerate(instructions, 1):
                    f.write(f"{i}. {instruction}\n")
                f.write("\n## API文档\n\n")
                f.write("启动后访问: http://localhost:8000/docs\n")
            saved_files.append("README.md")

        print(f"✅ 成功保存 {len(saved_files)} 个文件:")
        for file in saved_files:
            print(f"   - {file}")

        # 步骤5: 运行说明
        print("\n🚀 步骤5: 如何运行生成的项目")
        print("-" * 30)

        for i, instruction in enumerate(instructions, 1):
            print(f"{i}. {instruction}")

        print(f"\n📂 项目位置: {os.path.abspath(project_dir)}")
        print(f"🌐 API文档: http://localhost:8000/docs")

        return True

    except Exception as e:
        print(f"❌ 演示失败: {e}")
        return False


if __name__ == "__main__":
    print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    success = demo_complete_workflow()

    if success:
        print("\n🎉 演示完成! 您现在有了一个完整的Python Web应用!")
        print("💡 提示: 请确保后端服务(http://localhost:8001)正在运行")
    else:
        print("\n❌ 演示失败，请检查错误信息")

    print(f"结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")