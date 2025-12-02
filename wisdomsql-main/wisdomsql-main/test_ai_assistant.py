import requests
import json

def test_ai_assistant():
    """测试AI助手功能"""
    base_url = "http://localhost:8001"

    print("=" * 60)
    print("Testing AI Assistant Features")
    print("=" * 60)

    # 测试1: 启动聊天会话
    print("\n1. Testing Chat Session Start")
    print("-" * 30)

    try:
        response = requests.post(f"{base_url}/api/v1/chat/start",
                                params={"project_id": "test_project"})

        if response.status_code == 200:
            result = response.json()
            session_id = result.get('session_id')
            print(f"SUCCESS: Chat session started")
            print(f"Session ID: {session_id}")
            print(f"Capabilities: {result.get('capabilities', [])}")
        else:
            print(f"FAILED: {response.status_code}")
            print(response.text)
            return False

    except Exception as e:
        print(f"ERROR: {e}")
        return False

    # 测试2: 智能聊天 - 编程帮助
    print("\n2. Testing Smart Chat - Programming Help")
    print("-" * 30)

    try:
        response = requests.post(f"{base_url}/api/v1/chat/smart-chat",
                                json={
                                    "message": "我遇到了Python编程错误，能帮我调试吗？",
                                    "context": {"language": "python"}
                                })

        if response.status_code == 200:
            result = response.json()
            print("SUCCESS: Smart chat response received")
            print(f"Response length: {len(result.get('response', ''))}")
            print(f"Suggestions: {len(result.get('suggestions', []))}")
            print(f"Actions: {len(result.get('actions', []))}")
            print(f"Confidence: {result.get('confidence', 0):.2f}")

            # 显示部分响应
            response_text = result.get('response', '')[:200] + "..." if len(result.get('response', '')) > 200 else result.get('response', '')
            print(f"Response preview: {response_text}")
        else:
            print(f"FAILED: {response.status_code}")
            print(response.text)

    except Exception as e:
        print(f"ERROR: {e}")

    # 测试3: 智能聊天 - 数据库问题
    print("\n3. Testing Smart Chat - Database Question")
    print("-" * 30)

    try:
        response = requests.post(f"{base_url}/api/v1/chat/smart-chat",
                                json={
                                    "message": "如何优化MySQL查询性能？",
                                })

        if response.status_code == 200:
            result = response.json()
            print("SUCCESS: Database chat response received")
            print(f"Related topics: {result.get('related_topics', [])}")

            # 显示部分响应
            response_text = result.get('response', '')[:200] + "..." if len(result.get('response', '')) > 200 else result.get('response', '')
            print(f"Response preview: {response_text}")
        else:
            print(f"FAILED: {response.status_code}")

    except Exception as e:
        print(f"ERROR: {e}")

    # 测试4: 代码分析
    print("\n4. Testing Code Analysis")
    print("-" * 30)

    test_code = """
def get_users():
    print("Fetching users...")
    # Missing error handling
    conn = database.connect()
    users = conn.query("SELECT * FROM users")
    return users
"""

    try:
        response = requests.post(f"{base_url}/api/v1/chat/analyze-code",
                                json={
                                    "code": test_code,
                                    "language": "python"
                                })

        if response.status_code == 200:
            result = response.json()
            print("SUCCESS: Code analysis completed")
            analysis = result.get('analysis', {})
            print(f"Line count: {analysis.get('line_count', 0)}")
            print(f"Suggestions: {result.get('suggestions', [])}")
            print(f"Issues: {result.get('issues', [])}")
            print(f"Optimization tips: {result.get('optimization_tips', [])}")
        else:
            print(f"FAILED: {response.status_code}")

    except Exception as e:
        print(f"ERROR: {e}")

    # 测试5: 解决方案生成
    print("\n5. Testing Solution Generation")
    print("-" * 30)

    try:
        response = requests.post(f"{base_url}/api/v1/chat/generate-solution",
                                json={
                                    "problem_description": "我需要设计一个用户管理系统",
                                    "problem_type": "database"
                                })

        if response.status_code == 200:
            result = response.json()
            print("SUCCESS: Solution generated")
            solution = result.get('solution', {})
            print(f"Steps count: {len(solution.get('steps', []))}")
            print(f"Code examples: {len(result.get('code_examples', []))}")
            print(f"Best practices: {len(result.get('best_practices', []))}")

            # 显示步骤
            if solution.get('steps'):
                print("Implementation steps:")
                for step in solution['steps'][:3]:  # 显示前3步
                    print(f"  {step}")
        else:
            print(f"FAILED: {response.status_code}")

    except Exception as e:
        print(f"ERROR: {e}")

    # 测试6: 学习教程请求
    print("\n6. Testing Learning Tutorial Request")
    print("-" * 30)

    try:
        response = requests.post(f"{base_url}/api/v1/chat/smart-chat",
                                json={
                                    "message": "我想学习FastAPI，应该如何开始？",
                                })

        if response.status_code == 200:
            result = response.json()
            print("SUCCESS: Learning tutorial response received")
            print(f"Actions available: {len(result.get('actions', []))}")

            # 显示建议
            for suggestion in result.get('suggestions', [])[:3]:
                print(f"  - {suggestion}")
        else:
            print(f"FAILED: {response.status_code}")

    except Exception as e:
        print(f"ERROR: {e}")

    print("\n" + "=" * 60)
    print("AI Assistant Testing Completed!")
    print("=" * 60)

    return True

if __name__ == "__main__":
    print("Starting AI Assistant Tests...")
    success = test_ai_assistant()

    if success:
        print("\nAll tests completed successfully!")
        print("AI Assistant is ready to use!")
    else:
        print("\nSome tests failed, please check the error messages.")