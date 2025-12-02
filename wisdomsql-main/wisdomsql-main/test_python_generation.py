import requests
import json

def test_python_generation():
    """测试Python代码生成功能"""
    base_url = "http://localhost:8001"

    # 测试数据
    test_schema = {
        "name": "test_blog",
        "description": "测试博客系统",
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
                        "name": "created_at",
                        "data_type": "DATETIME",
                        "nullable": False,
                        "default": "CURRENT_TIMESTAMP",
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
                        "comment": "文章标题"
                    },
                    {
                        "name": "content",
                        "data_type": "TEXT",
                        "nullable": True,
                        "comment": "文章内容"
                    },
                    {
                        "name": "user_id",
                        "data_type": "BIGINT",
                        "nullable": False,
                        "comment": "用户ID"
                    }
                ],
                "indexes": [],
                "foreign_keys": []
            }
        ],
        "sql_statements": []
    }

    try:
        print("Testing Python code generation...")
        response = requests.post(f"{base_url}/api/v1/python/generate", json={
            "database_schema": test_schema,
            "options": {
                "include_models": True,
                "include_api": True,
                "include_crud": True,
                "include_tests": True,
                "include_docker": True
            }
        }, timeout=15)

        if response.status_code == 200:
            result = response.json()
            print("✅ Python generation successful!")
            print(f"Generated {len(result.get('code', {}))} components")

            # 显示生成的文件结构
            structure = result.get('structure', {})
            print("\n📁 Project Structure:")
            print(json.dumps(structure, indent=2, ensure_ascii=False))

            # 显示统计信息
            stats = result.get('statistics', {})
            print(f"\n📊 Statistics:")
            print(f"  Tables: {stats.get('tables_count', 0)}")
            print(f"  Models: {stats.get('models_count', 0)}")
            print(f"  API Endpoints: {stats.get('api_endpoints', 0)}")
            print(f"  Generated Files: {stats.get('generated_files', 0)}")

            # 显示部分代码示例
            code = result.get('code', {})
            print(f"\n📄 Generated Code Samples:")

            if code.get('models'):
                print("  📝 Models.py (first 500 chars):")
                print("  " + code['models'][:500].replace('\n', '\n  ') + "...")

            if code.get('requirements'):
                print("  📦 Requirements.txt:")
                print("  " + code['requirements'].strip())

            # 显示运行说明
            instructions = result.get('instructions', [])
            print(f"\n🚀 Run Instructions:")
            for i, instruction in enumerate(instructions, 1):
                print(f"  {i}. {instruction}")

            return True
        else:
            print(f"❌ Python generation failed: {response.status_code}")
            print(response.text)
            return False

    except Exception as e:
        print(f"❌ Request failed: {e}")
        return False

def test_python_from_sql():
    """测试从SQL生成Python代码"""
    base_url = "http://localhost:8001"

    sql_statements = [
        """CREATE TABLE `users` (
            `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '用户ID',
            `username` VARCHAR(50) NOT NULL COMMENT '用户名',
            `email` VARCHAR(100) NULL COMMENT '邮箱地址',
            `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            PRIMARY KEY (`id`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';"""
    ]

    try:
        print("\nTesting Python generation from SQL...")
        response = requests.post(f"{base_url}/api/v1/python/generate-from-sql",
                                params={"project_name": "my_project"},
                                json=sql_statements, timeout=15)

        if response.status_code == 200:
            result = response.json()
            print("✅ Python generation from SQL successful!")
            print(f"Generated {len(result.get('code', {}))} components")
            return True
        else:
            print(f"❌ Python generation from SQL failed: {response.status_code}")
            print(response.text)
            return False

    except Exception as e:
        print(f"❌ Request failed: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Testing Python Code Generation...")

    success1 = test_python_generation()
    success2 = test_python_from_sql()

    if success1 and success2:
        print("\n🎉 All Python generation tests passed!")
    else:
        print("\n❌ Some tests failed!")