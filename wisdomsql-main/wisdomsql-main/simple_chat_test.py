#!/usr/bin/env python3
"""
简单聊天功能测试
"""

import requests
import json

def test_chat():
    print("开始聊天功能测试...")

    # 启动会话
    try:
        response = requests.post("http://localhost:8001/api/v1/chat/start?project_id=test_project", timeout=10)
        if response.status_code == 200:
            data = response.json()
            session_id = data["session_id"]
            print("成功创建会话:", session_id)
        else:
            print("启动会话失败:", response.status_code)
            return False
    except Exception as e:
        print("启动会话异常:", e)
        return False

    # 发送消息
    try:
        test_message = "我想设计一个电商系统数据库"
        response = requests.post(
            f"http://localhost:8001/api/v1/chat/{session_id}/message",
            params={"message": test_message},
            timeout=30
        )

        if response.status_code == 200:
            data = response.json()
            print("收到AI回复:")
            print(data["message"][:200] + "...")
            print("建议数量:", len(data.get("suggestions", [])))
            print("操作数量:", len(data.get("actions", [])))
            return True
        else:
            print("发送消息失败:", response.status_code)
            print("响应:", response.text)
            return False
    except Exception as e:
        print("发送消息异常:", e)
        return False

if __name__ == "__main__":
    success = test_chat()
    if success:
        print("\n聊天功能测试通过!")
    else:
        print("\n聊天功能测试失败!")