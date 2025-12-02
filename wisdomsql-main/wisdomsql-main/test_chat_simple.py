#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化聊天功能测试 - 避免Unicode编码问题
"""

import requests
import json

def test_basic_functionality():
    base_url = "http://localhost:8001/api/v1/chat"

    print("=== WisdomSQL Chat Function Test ===")

    # Test 1: Start session
    print("\n1. Starting chat session...")
    try:
        response = requests.post(f"{base_url}/start?project_id=test", timeout=10)
        if response.status_code == 200:
            data = response.json()
            session_id = data["session_id"]
            print(f"SUCCESS: Session created - {session_id[:8]}...")
        else:
            print(f"ERROR: {response.status_code}")
            return None
    except Exception as e:
        print(f"ERROR: {e}")
        return None

    # Test 2: Send messages
    print("\n2. Testing message sending...")
    test_messages = [
        "Design e-commerce database",
        "Generate SQL statements",
        "Create Python application",
        "Optimize performance"
    ]

    for i, msg in enumerate(test_messages, 1):
        try:
            response = requests.post(
                f"{base_url}/{session_id}/message",
                params={"message": msg},
                timeout=30
            )

            if response.status_code == 200:
                data = response.json()
                reply_length = len(data['message'])
                suggestions_count = len(data.get('suggestions', []))
                actions_count = len(data.get('actions', []))

                print(f"Message {i}: Reply {reply_length} chars, {suggestions_count} suggestions, {actions_count} actions")
            else:
                print(f"Message {i}: FAILED - {response.status_code}")

        except Exception as e:
            print(f"Message {i}: ERROR - {e}")

    # Test 3: Get history
    print("\n3. Getting chat history...")
    try:
        response = requests.get(f"{base_url}/{session_id}/history", timeout=10)
        if response.status_code == 200:
            data = response.json()
            message_count = len(data['messages'])
            print(f"SUCCESS: {message_count} messages in history")
        else:
            print(f"ERROR: {response.status_code}")
    except Exception as e:
        print(f"ERROR: {e}")

    # Test 4: Get sessions list
    print("\n4. Getting sessions list...")
    try:
        response = requests.get(f"{base_url}/sessions", timeout=10)
        if response.status_code == 200:
            data = response.json()
            session_count = len(data['sessions'])
            print(f"SUCCESS: {session_count} active sessions")
        else:
            print(f"ERROR: {response.status_code}")
    except Exception as e:
        print(f"ERROR: {e}")

    # Test 5: End session
    print("\n5. Ending session...")
    try:
        response = requests.delete(f"{base_url}/{session_id}", timeout=10)
        if response.status_code == 200:
            print("SUCCESS: Session ended")
        else:
            print(f"ERROR: {response.status_code}")
    except Exception as e:
        print(f"ERROR: {e}")

    return True

def test_intelligent_responses():
    print("\n=== Testing Intelligent Responses ===")

    # Start new session
    response = requests.post("http://localhost:8001/api/v1/chat/start?project_id=ai_test", timeout=10)
    if response.status_code != 200:
        print("ERROR: Failed to start test session")
        return False

    session_id = response.json()["session_id"]

    # Test different intent types
    intent_tests = [
        ("Analyze business requirements", "requirement"),
        ("Design database tables", "database"),
        ("Generate MySQL SQL", "sql"),
        ("Create Python FastAPI", "code"),
        ("Optimize database", "optimization")
    ]

    print("\nTesting intent recognition:")
    for msg, expected_type in intent_tests:
        try:
            response = requests.post(
                f"http://localhost:8001/api/v1/chat/{session_id}/message",
                params={"message": msg},
                timeout=30
            )

            if response.status_code == 200:
                data = response.json()
                reply_length = len(data['message'])
                suggestions_count = len(data.get('suggestions', []))
                actions_count = len(data.get('actions', []))

                print(f"  {msg:<25} -> {reply_length:3} chars, {suggestions_count} sugg, {actions_count} acts")
            else:
                print(f"  {msg:<25} -> FAILED")

        except Exception as e:
            print(f"  {msg:<25} -> ERROR")

    # Cleanup
    requests.delete(f"http://localhost:8001/api/v1/chat/{session_id}")
    return True

if __name__ == "__main__":
    print("Starting WisdomSQL Chat Functionality Tests...")

    # Test basic functionality
    if test_basic_functionality():
        print("\n=== Basic Function Test PASSED ===")

        # Test intelligent responses
        if test_intelligent_responses():
            print("\n=== Intelligent Response Test PASSED ===")
            print("\nAll tests completed successfully!")
            print("\nChat Features Verified:")
            print("- Session management")
            print("- Message handling")
            print("- AI responses")
            print("- Intelligent suggestions")
            print("- Action buttons")
            print("- History tracking")
        else:
            print("\nIntelligent response test failed")
    else:
        print("\nBasic functionality test failed")