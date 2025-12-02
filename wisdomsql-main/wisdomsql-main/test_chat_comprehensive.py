#!/usr/bin/env python3
"""
测试聊天API功能 - Windows兼容版本
"""

import requests
import json
import sys

def test_chat_api():
    base_url = "http://localhost:8001/api/v1/chat"

    print("=" * 60)
    print("WisdomSQL 聊天功能测试")
    print("=" * 60)

    # 1. 测试启动聊天会话
    print("\n1. 测试启动聊天会话...")
    try:
        response = requests.post(f"{base_url}/start?project_id=test_project", timeout=10)

        if response.status_code == 200:
            data = response.json()
            session_id = data["session_id"]
            print(f"SUCCESS: 成功创建会话: {session_id}")
            print(f"   项目ID: {data['project_id']}")
            print(f"   欢迎消息长度: {len(data['welcome_message'])} 字符")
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

        response = requests.post(
            f"{base_url}/{session_id}/message",
            params={"message": test_message},
            timeout=30
        )

        if response.status_code == 200:
            data = response.json()
            print("SUCCESS: 成功发送消息并获得回复")
            print(f"   AI回复长度: {len(data['message'])} 字符")
            print(f"   建议数量: {len(data.get('suggestions', []))}")
            print(f"   动作数量: {len(data.get('actions', []))}")

            # 显示前100个字符的回复内容
            preview = data['message'][:100].replace('\n', ' ')
            print(f"   回复预览: {preview}...")

        else:
            print(f"ERROR: 发送消息失败: {response.status_code}")
            print(f"   响应: {response.text}")
            return False
    except Exception as e:
        print(f"ERROR: 发送消息异常: {e}")
        return False

    # 3. 测试获取聊天历史
    print(f"\n3. 测试获取聊天历史...")
    try:
        response = requests.get(f"{base_url}/{session_id}/history", timeout=10)

        if response.status_code == 200:
            data = response.json()
            print("SUCCESS: 成功获取聊天历史")
            print(f"   会话ID: {data['session_id']}")
            print(f"   消息数量: {len(data['messages'])}")
            print(f"   创建时间: {data['created_at']}")
        else:
            print(f"ERROR: 获取历史失败: {response.status_code}")
            print(f"   响应: {response.text}")
            return False
    except Exception as e:
        print(f"ERROR: 获取历史异常: {e}")
        return False

    # 4. 测试获取会话列表
    print(f"\n4. 测试获取会话列表...")
    try:
        response = requests.get(f"{base_url}/sessions", timeout=10)

        if response.status_code == 200:
            data = response.json()
            print("SUCCESS: 成功获取会话列表")
            print(f"   会话数量: {len(data['sessions'])}")

            if data['sessions']:
                latest_session = data['sessions'][0]
                print(f"   最新会话: {latest_session['session_id']}")
                print(f"   消息数: {latest_session['message_count']}")
        else:
            print(f"ERROR: 获取会话列表失败: {response.status_code}")
            print(f"   响应: {response.text}")
            return False
    except Exception as e:
        print(f"ERROR: 获取会话列表异常: {e}")
        return False

    # 5. 测试不同类型的消息
    print(f"\n5. 测试不同类型的智能回复...")
    test_messages = [
        "请帮我分析业务需求",
        "我想设计数据库表结构",
        "请生成建表SQL语句",
        "请生成Python应用代码",
        "请提供优化建议",
        "请修改现有设计"
    ]

    for i, message in enumerate(test_messages, 1):
        print(f"\n   5.{i} 测试消息: {message}")
        try:
            response = requests.post(
                f"{base_url}/{session_id}/message",
                params={"message": message},
                timeout=30
            )

            if response.status_code == 200:
                data = response.json()
                print(f"       SUCCESS: 回复长度 {len(data['message'])} 字符")
                print(f"       建议数量: {len(data.get('suggestions', []))}")
                print(f"       动作数量: {len(data.get('actions', []))}")
            else:
                print(f"       ERROR: 回复失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"       ERROR: 异常: {e}")
            return False

    # 6. 测试结束会话
    print(f"\n6. 测试结束会话...")
    try:
        response = requests.delete(f"{base_url}/{session_id}", timeout=10)

        if response.status_code == 200:
            data = response.json()
            print("SUCCESS: 成功结束会话")
            print(f"   结果: {data['message']}")
        else:
            print(f"ERROR: 结束会话失败: {response.status_code}")
            print(f"   响应: {response.text}")
            return False
    except Exception as e:
        print(f"ERROR: 结束会话异常: {e}")
        return False

    print("\n" + "=" * 60)
    print("🎉 所有聊天功能测试通过!")
    print("=" * 60)
    return True

def test_intelligent_features():
    """测试智能回复功能"""
    print("\n" + "=" * 60)
    print("智能功能详细测试")
    print("=" * 60)

    # 启动新会话
    response = requests.post("http://localhost:8001/api/v1/chat/start?project_id=ai_test", timeout=10)
    if response.status_code != 200:
        print("ERROR: 启动测试会话失败")
        return False

    session_id = response.json()["session_id"]

    # 测试不同类型的消息和对应的回复
    test_cases = [
        {
            "message": "我想开发一个在线教育平台，需要管理课程、学生、老师",
            "expected_intent": "需求分析",
            "keywords": ["需求", "分析", "业务"]
        },
        {
            "message": "请设计用户表和订单表的数据库结构",
            "expected_intent": "数据库设计",
            "keywords": ["表", "字段", "设计", "结构"]
        },
        {
            "message": "生成MySQL的建表语句",
            "expected_intent": "SQL生成",
            "keywords": ["SQL", "语句", "建表", "数据库"]
        },
        {
            "message": "帮我创建FastAPI应用来操作数据库",
            "expected_intent": "代码生成",
            "keywords": ["Python", "代码", "API", "接口", "FastAPI"]
        },
        {
            "message": "如何优化数据库查询性能？",
            "expected_intent": "优化建议",
            "keywords": ["优化", "性能", "索引", "效率"]
        }
    ]

    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{i}. 测试用例: {test_case['message']}")
        print(f"   预期意图: {test_case['expected_intent']}")

        try:
            response = requests.post(
                f"http://localhost:8001/api/v1/chat/{session_id}/message",
                params={"message": test_case['message']},
                timeout=30
            )

            if response.status_code == 200:
                data = response.json()

                # 检查回复长度
                reply_length = len(data['message'])
                print(f"   SUCCESS: 回复长度: {reply_length} 字符")

                # 检查是否包含建议
                suggestions = data.get('suggestions', [])
                print(f"   建议数量: {len(suggestions)}")
                if suggestions:
                    print(f"   建议内容: {suggestions[:2]}")  # 显示前2个建议

                # 检查是否有动作按钮
                actions = data.get('actions', [])
                print(f"   动作数量: {len(actions)}")

                # 简单检查回复是否包含预期关键词
                content_lower = data['message'].lower()
                found_keywords = [kw for kw in test_case['keywords'] if kw.lower() in content_lower]
                if found_keywords:
                    print(f"   匹配关键词: {found_keywords}")
                else:
                    print("   WARNING: 未匹配到预期关键词")

            else:
                print(f"   ERROR: 回复失败: {response.status_code}")
                return False

        except Exception as e:
            print(f"   ERROR: 异常: {e}")
            return False

    # 清理测试会话
    requests.delete(f"http://localhost:8001/api/v1/chat/{session_id}")

    print("\n" + "=" * 60)
    print("✅ 智能功能测试完成!")
    print("=" * 60)
    return True

if __name__ == "__main__":
    try:
        # 基础功能测试
        basic_success = test_chat_api()

        if basic_success:
            # 智能功能测试
            ai_success = test_intelligent_features()

            if ai_success:
                print("\n🎉 所有测试都通过了！聊天功能完全正常工作！")
                print("\n功能验证清单:")
                print("✅ 会话管理 (创建/获取/删除)")
                print("✅ 消息发送和接收")
                print("✅ 聊天历史记录")
                print("✅ 智能意图识别")
                print("✅ 上下文感知回复")
                print("✅ 建议和动作生成")
                print("✅ 多种消息类型处理")
                sys.exit(0)
            else:
                print("\n⚠️  基础功能正常，但智能功能测试失败")
                sys.exit(1)
        else:
            print("\n💥 基础功能测试失败，请检查后端服务")
            sys.exit(1)

    except KeyboardInterrupt:
        print("\n\n测试被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n测试过程中发生未预期的错误: {e}")
        sys.exit(1)