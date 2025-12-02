import requests
import json
import os
from datetime import datetime

def demo_complete_workflow():
    """演示完整的工作流程"""
    base_url = "http://localhost:8001"

    print("=" * 60)
    print("WisdomSQL Python Code Generation Demo")
    print("=" * 60)

    # 步骤1: 设计数据库
    print("\nStep 1: Design Database Structure")
    print("-" * 30)

    database_design = {
        "name": "blog_system",
        "description": "Blog Management System",
        "tables": [
            {
                "name": "users",
                "comment": "User table",
                "columns": [
                    {
                        "name": "id",
                        "data_type": "BIGINT",
                        "nullable": False,
                        "primary_key": True,
                        "auto_increment": True,
                        "comment": "User ID"
                    },
                    {
                        "name": "username",
                        "data_type": "VARCHAR",
                        "length": 50,
                        "nullable": False,
                        "comment": "Username"
                    },
                    {
                        "name": "email",
                        "data_type": "VARCHAR",
                        "length": 100,
                        "nullable": True,
                        "comment": "Email address"
                    }
                ],
                "indexes": [],
                "foreign_keys": []
            }
        ],
        "sql_statements": []
    }

    print(f"Design completed: {len(database_design['tables'])} tables")
    for table in database_design['tables']:
        print(f"   - {table['name']}: {table['comment']} ({len(table['columns'])} fields)")

    # 步骤2: 生成Python代码
    print("\nStep 2: Generate Python Application Code")
    print("-" * 30)

    try:
        response = requests.post(f"{base_url}/api/v1/python/generate", json={
            "database_schema": database_design,
            "options": {
                "include_models": True,
                "include_api": True,
                "include_crud": True,
                "include_tests": True,
                "include_docker": True
            }
        }, timeout=30)

        if response.status_code != 200:
            print(f"Generation failed: {response.status_code}")
            print(response.text)
            return False

        result = response.json()
        print("Python code generation successful!")

        # 显示统计信息
        stats = result.get('statistics', {})
        print(f"Generation Statistics:")
        print(f"   - Tables: {stats.get('tables_count', 0)}")
        print(f"   - Models: {stats.get('models_count', 0)}")
        print(f"   - API Endpoints: {stats.get('api_endpoints', 0)}")
        print(f"   - Generated Files: {stats.get('generated_files', 0)}")

        # 步骤3: 展示生成的代码
        print("\nStep 3: Generated Code Examples")
        print("-" * 30)

        code = result.get('code', {})

        # 显示模型代码
        if code.get('models'):
            print("SQLAlchemy Models:")
            models_sample = code['models'][:500] + "..." if len(code['models']) > 500 else code['models']
            print(models_sample)
            print()

        # 显示依赖文件
        if code.get('requirements'):
            print("Requirements.txt:")
            print(code['requirements'])
            print()

        # 步骤4: 保存生成的代码
        print("\nStep 4: Save Generated Project")
        print("-" * 30)

        # 创建项目目录
        project_dir = "generated_blog_app"
        if not os.path.exists(project_dir):
            os.makedirs(project_dir)
            print(f"Created project directory: {project_dir}")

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

        print(f"Successfully saved {len(saved_files)} files:")
        for file in saved_files:
            print(f"   - {file}")

        # 步骤5: 运行说明
        print("\nStep 5: How to Run the Generated Project")
        print("-" * 30)

        instructions = result.get('instructions', [])
        for i, instruction in enumerate(instructions, 1):
            print(f"{i}. {instruction}")

        print(f"\nProject location: {os.path.abspath(project_dir)}")
        print(f"API documentation: http://localhost:8000/docs")

        return True

    except Exception as e:
        print(f"Demo failed: {e}")
        return False


if __name__ == "__main__":
    print(f"Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    success = demo_complete_workflow()

    if success:
        print("\nDemo completed! You now have a complete Python Web application!")
        print("Tip: Make sure the backend service (http://localhost:8001) is running")
    else:
        print("\nDemo failed, please check the error messages")

    print(f"End time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")