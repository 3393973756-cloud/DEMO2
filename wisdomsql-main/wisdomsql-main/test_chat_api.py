#!/usr/bin/env python3
"""
测试聊天API功能
"""

import requests
import json

def test_chat_functionality():
    base_url = "http://localhost:8001/api/v1/chat"

    print("开始测试聊天API功能...")

    # 1. 测试启动聊天会话
    print("\n1. 测试启动聊天会话...")
    try:
        response = requests.post(f"{base_url}/start?project_id=test_project", timeout=10)

        if response.status_code == 200:
            data = response.json()
            session_id = data["session_id"]
            print(f"SUCCESS: 成功创建会话: {session_id}")
            print(f"   项目ID: {data['project_id']}")
            print(f"   欢迎消息: {data['welcome_message'][:50]}...")
        else:
            print(f"ERROR: 启动会话失败: {response.status_code}")
            print(f"   响应: {response.text}")
            return False
    except Exception as e:
        print(f"ERROR: 启动会话异常: {e}")
        return False

    # 2. 测试发送消息
    print(f"\n2. 测试发送消息到会话 {session_id}...")
    try:
        test_message = "我想设计一个电商系统数据库，包含用户管理、商品管理、订单处理等功能"

        # 使用POST请求发送消息
        response = requests.post(
            f"{base_url}/{session_id}/message",
            params={"message": test_message},
            timeout=30
        )

        if response.status_code == 200:
            data = response.json()
            print("✅ 成功发送消息并获得回复")
            print(f"   AI回复: {data['message'][:100]}...")
            print(f"   建议数量: {len(data.get('suggestions', []))}")
            print(f"   动作数量: {len(data.get('actions', []))}")
        else:
            print(f"❌ 发送消息失败: {response.status_code}")
            print(f"   响应: {response.text}")
            return False
    except Exception as e:
        print(f"❌ 发送消息异常: {e}")
        return False

    # 3. 测试获取聊天历史
    print(f"\n3. 测试获取聊天历史...")
    try:
        response = requests.get(f"{base_url}/{session_id}/history", timeout=10)

        if response.status_code == 200:
            data = response.json()
            print("✅ 成功获取聊天历史")
            print(f"   会话ID: {data['session_id']}")
            print(f"   消息数量: {len(data['messages'])}")
            print(f"   创建时间: {data['created_at']}")
        else:
            print(f"❌ 获取历史失败: {response.status_code}")
            print(f"   响应: {response.text}")
            return False
    except Exception as e:
        print(f"❌ 获取历史异常: {e}")
        return False

    # 4. 测试获取会话列表
    print(f"\n4. 测试获取会话列表...")
    try:
        response = requests.get(f"{base_url}/sessions", timeout=10)

        if response.status_code == 200:
            data = response.json()
            print("✅ 成功获取会话列表")
            print(f"   会话数量: {len(data['sessions'])}")

            if data['sessions']:
                latest_session = data['sessions'][0]
                print(f"   最新会话: {latest_session['session_id']}")
                print(f"   消息数: {latest_session['message_count']}")
        else:
            print(f"❌ 获取会话列表失败: {response.status_code}")
            print(f"   响应: {response.text}")
            return False
    except Exception as e:
        print(f"❌ 获取会话列表异常: {e}")
        return False

    # 5. 测试结束会话
    print(f"\n5. 测试结束会话...")
    try:
        response = requests.delete(f"{base_url}/{session_id}", timeout=10)

        if response.status_code == 200:
            data = response.json()
            print("✅ 成功结束会话")
            print(f"   结果: {data['message']}")
        else:
            print(f"❌ 结束会话失败: {response.status_code}")
            print(f"   响应: {response.text}")
            return False
    except Exception as e:
        print(f"❌ 结束会话异常: {e}")
        return False

    print("\n🎉 所有聊天功能测试通过!")
    return True

def test_intelligent_responses():
    """测试智能回复功能"""
    print("\n🤖 测试智能回复功能...")

    # 启动新会话
    response = requests.post("http://localhost:8001/api/v1/chat/start?project_id=ai_test", timeout=10)
    if response.status_code != 200:
        print("❌ 启动测试会话失败")
        return False

    session_id = response.json()["session_id"]

    # 测试不同类型的消息
    test_messages = [
        "请帮我分析业务需求",
        "我想设计数据库表结构",
        "请生成建表SQL语句",
        "请生成Python应用代码",
        "请提供优化建议",
        "请修改现有设计"
    ]

    for i, message in enumerate(test_messages, 1):
        print(f"\n{i}. 测试消息: {message}")
        try:
            response = requests.post(
                f"http://localhost:8001/api/v1/chat/{session_id}/message",
                params={"message": message},
                timeout=30
            )

            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ 回复长度: {len(data['message'])} 字符")
                print(f"   ✅ 建议数量: {len(data.get('suggestions', []))}")
                print(f"   ✅ 动作数量: {len(data.get('actions', []))}")
            else:
                print(f"   ❌ 回复失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"   ❌ 异常: {e}")
            return False

    print("\n✅ 智能回复功能测试通过!")
    return True

if __name__ == "__main__":
    print("=" * 60)
    print("WisdomSQL 聊天功能测试")
    print("=" * 60)

    # 基础功能测试
    basic_success = test_chat_functionality()

    if basic_success:
        # 智能回复测试
        ai_success = test_intelligent_responses()

        if ai_success:
            print("\n🎉 所有测试都通过了！聊天功能正常工作！")
        else:
            print("\n⚠️  基础功能正常，但智能回复测试失败")
    else:
        print("\n💥 基础功能测试失败，请检查后端服务")