import requests
import json

def test_api():
    base_url = "http://localhost:8001"

    # Test health
    try:
        resp = requests.get(f"{base_url}/health", timeout=5)
        print(f"Health check: {resp.status_code} - {resp.json()}")
    except Exception as e:
        print(f"Health check failed: {e}")
        return False

    # Test SQL generation
    try:
        sql_data = {
            "tables": [{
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
                ]
            }],
            "db_name": "test_db"
        }

        resp = requests.post(f"{base_url}/api/v1/sql/generate", json=sql_data, timeout=10)
        print(f"SQL generation: {resp.status_code}")

        if resp.status_code == 200:
            result = resp.json()
            print(f"Generated {len(result.get('tables', []))} tables")
            print("SQL statements:")
            for sql in result.get('sql_statements', [])[:3]:
                print(f"  {sql[:80]}...")
            return True
        else:
            print(f"Error: {resp.text}")

    except Exception as e:
        print(f"SQL generation failed: {e}")

    return False

if __name__ == "__main__":
    print("Testing WisdomSQL Backend...")
    if test_api():
        print("All tests passed!")
    else:
        print("Some tests failed!")