import requests
import json

def test_python_generation():
    """测试Python代码生成功能"""
    base_url = "http://localhost:8001"

    # 测试数据
    test_schema = {
        "name": "test_blog",
        "description": "Test Blog System",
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
                "include_crud": True
            }
        }, timeout=15)

        if response.status_code == 200:
            result = response.json()
            print("SUCCESS: Python generation completed!")
            print(f"Generated {len(result.get('code', {}))} components")

            # 显示统计信息
            stats = result.get('statistics', {})
            print(f"Statistics:")
            print(f"  Tables: {stats.get('tables_count', 0)}")
            print(f"  Models: {stats.get('models_count', 0)}")
            print(f"  API Endpoints: {stats.get('api_endpoints', 0)}")
            print(f"  Generated Files: {stats.get('generated_files', 0)}")

            # 显示代码示例
            code = result.get('code', {})
            if code.get('models'):
                print("Models.py sample:")
                print(code['models'][:300] + "...")

            if code.get('requirements'):
                print("Requirements.txt:")
                print(code['requirements'])

            return True
        else:
            print(f"FAILED: {response.status_code}")
            print(response.text)
            return False

    except Exception as e:
        print(f"ERROR: {e}")
        return False

if __name__ == "__main__":
    print("Testing Python Code Generation...")
    if test_python_generation():
        print("All tests passed!")
    else:
        print("Tests failed!")