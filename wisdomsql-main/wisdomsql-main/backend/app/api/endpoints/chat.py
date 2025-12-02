"""
增强的AI聊天助手 API 端点
"""

from fastapi import APIRouter, HTTPException
from app.models.schemas import ChatMessage, ChatSession
from typing import List, Dict, Any, Optional
import uuid
import re
import json
from datetime import datetime
import asyncio
from pydantic import BaseModel

router = APIRouter()

# 内存存储会话（实际应用中应该使用数据库）
chat_sessions = {}

@router.post("/start")
async def start_chat_session(project_id: str):
    """
    开始新的聊天会话

    Args:
        project_id: 项目ID

    Returns:
        Dict: 会话信息
    """
    try:
        session_id = str(uuid.uuid4())

        chat_session = ChatSession(
            session_id=session_id,
            project_id=project_id,
            messages=[
                ChatMessage(
                    role="system",
                    content="""🤖 您好！我是 WisdomSQL 智能助手，您的专属数据库设计和开发顾问！

🎯 我的核心能力：
• 📊 需求分析 - 从自然语言中精确提取业务需求
• 🎨 E-R 建模 - 自动生成专业的实体关系图
• 💾 SQL 生成 - 创建生产级的数据库建表语句
• 🐍 Python 开发 - 生成完整的 FastAPI + SQLAlchemy 应用
• 🔧 代码优化 - 提供性能优化和最佳实践建议
• 📚 技术咨询 - 数据库设计、架构选择等建议

💡 我可以帮您：
1. 将业务需求转换为数据库设计
2. 优化现有数据库结构
3. 生成完整的 Web 应用代码
4. 解决技术难题和提供最佳实践
5. 解释复杂的技术概念

🚀 现在就开始吧！告诉我您想要做什么，我会为您提供最专业的解决方案。"""
                )
            ]
        )

        chat_sessions[session_id] = chat_session

        return {
            "session_id": session_id,
            "project_id": project_id,
            "welcome_message": chat_session.messages[0].content,
            "capabilities": [
                "需求分析与数据库设计",
                "SQL代码生成与优化",
                "Python应用开发",
                "技术咨询服务",
                "代码审查与建议"
            ]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"启动聊天会话失败: {str(e)}")


@router.post("/smart-chat")
async def smart_chat(message: str, context: Optional[Dict[str, Any]] = None):
    """
    智能聊天 - 无需会话的即时对话
    """
    try:
        # 使用智能响应系统
        response = await _generate_intelligent_response(message, context)

        return {
            "success": True,
            "response": response["content"],
            "suggestions": response.get("suggestions", []),
            "actions": response.get("actions", []),
            "related_topics": response.get("related_topics", []),
            "confidence": response.get("confidence", 0.9)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"智能聊天失败: {str(e)}")


@router.post("/analyze-code")
async def analyze_code(code: str, language: str = "python"):
    """
    代码分析功能
    """
    try:
        analysis = await _analyze_code_snippet(code, language)

        return {
            "success": True,
            "analysis": analysis,
            "suggestions": analysis.get("suggestions", []),
            "issues": analysis.get("issues", []),
            "optimization_tips": analysis.get("optimization_tips", [])
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"代码分析失败: {str(e)}")


@router.post("/generate-solution")
async def generate_solution(problem_description: str, problem_type: str = "general"):
    """
    根据问题描述生成解决方案
    """
    try:
        solution = await _generate_problem_solution(problem_description, problem_type)

        return {
            "success": True,
            "solution": solution,
            "implementation_steps": solution.get("steps", []),
            "code_examples": solution.get("code_examples", []),
            "best_practices": solution.get("best_practices", [])
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"解决方案生成失败: {str(e)}")


class MessageRequest(BaseModel):
    message: str

@router.post("/{session_id}/message")
async def send_message(session_id: str, request: MessageRequest):
    """
    发送聊天消息

    Args:
        session_id: 会话ID
        message: 用户消息

    Returns:
        Dict: AI 回复
    """
    try:
        if session_id not in chat_sessions:
            raise HTTPException(status_code=404, detail="聊天会话不存在")

        session = chat_sessions[session_id]

        # 添加用户消息
        user_message = ChatMessage(
            role="user",
            content=request.message
        )
        session.messages.append(user_message)

        # 生成 AI 回复
        ai_response = await _generate_ai_response(request.message, session)
        ai_message = ChatMessage(
            role="assistant",
            content=ai_response["content"],
            suggestions=ai_response.get("suggestions", []),
            actions=ai_response.get("actions", [])
        )
        session.messages.append(ai_message)

        # 更新会话时间
        session.updated_at = datetime.now()

        return {
            "message": ai_response["content"],
            "suggestions": ai_response.get("suggestions", []),
            "actions": ai_response.get("actions", []),
            "session_info": {
                "message_count": len(session.messages),
                "last_update": session.updated_at.isoformat()
            }
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"发送消息失败: {str(e)}")


@router.get("/{session_id}/history")
async def get_chat_history(session_id: str):
    """
    获取聊天历史

    Args:
        session_id: 会话ID

    Returns:
        Dict: 聊天历史
    """
    try:
        if session_id not in chat_sessions:
            raise HTTPException(status_code=404, detail="聊天会话不存在")

        session = chat_sessions[session_id]

        return {
            "session_id": session_id,
            "project_id": session.project_id,
            "messages": [
                {
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.timestamp.isoformat()
                }
                for msg in session.messages
            ],
            "created_at": session.created_at.isoformat(),
            "updated_at": session.updated_at.isoformat()
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取聊天历史失败: {str(e)}")


@router.delete("/{session_id}")
async def end_chat_session(session_id: str):
    """
    结束聊天会话

    Args:
        session_id: 会话ID

    Returns:
        Dict: 操作结果
    """
    try:
        if session_id not in chat_sessions:
            raise HTTPException(status_code=404, detail="聊天会话不存在")

        del chat_sessions[session_id]

        return {"success": True, "message": "聊天会话已结束"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"结束聊天会话失败: {str(e)}")


@router.get("/sessions")
async def list_chat_sessions():
    """
    列出所有聊天会话

    Returns:
        Dict: 会话列表
    """
    try:
        sessions = []
        for session_id, session in chat_sessions.items():
            sessions.append({
                "session_id": session_id,
                "project_id": session.project_id,
                "message_count": len(session.messages),
                "created_at": session.created_at.isoformat(),
                "last_message": session.messages[-1].content if session.messages else ""
            })

        return {"sessions": sessions}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取会话列表失败: {str(e)}")


async def _generate_intelligent_response(message: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """生成智能响应"""
    message_lower = message.lower()

    # 意图识别
    intent = _analyze_intent_enhanced(message, context)

    # 根据意图生成回复
    if intent["type"] == "coding_help":
        return await _handle_coding_help(message, intent, context)
    elif intent["type"] == "database_question":
        return await _handle_database_question(message, intent, context)
    elif intent["type"] == "architecture_advice":
        return await _handle_architecture_advice(message, intent, context)
    elif intent["type"] == "learning_tutorial":
        return await _handle_learning_tutorial(message, intent, context)
    elif intent["type"] == "problem_solving":
        return await _handle_problem_solving(message, intent, context)
    elif intent["type"] == "code_review":
        return await _handle_code_review(message, intent, context)
    elif intent["type"] == "tech_explanation":
        return await _handle_tech_explanation(message, intent, context)
    else:
        return await _handle_general_inquiry_enhanced(message, intent, context)


async def _analyze_code_snippet(code: str, language: str) -> Dict[str, Any]:
    """分析代码片段"""
    analysis = {
        "language_detected": language,
        "line_count": len(code.split('\n')),
        "complexity": "medium",
        "suggestions": [],
        "issues": [],
        "optimization_tips": []
    }

    # Python 特定分析
    if language.lower() == "python":
        # 检查常见问题
        if "print(" in code and "logging" not in code:
            analysis["suggestions"].append("建议使用 logging 模块替代 print 语句")

        if len(code.split('\n')) > 50 and "def " not in code:
            analysis["suggestions"].append("代码较长，建议拆分为函数以提高可维护性")

        if "==" in code and "is" not in code and "id" in code:
            analysis["optimization_tips"].append("对于对象身份比较，使用 is 而不是 ==")

        # 检查异常处理
        if "try:" in code and "except" not in code:
            analysis["issues"].append("缺少异常处理")

    return analysis


async def _generate_problem_solution(problem_description: str, problem_type: str) -> Dict[str, Any]:
    """生成问题解决方案"""
    solutions = {
        "description": f"针对'{problem_description}'的解决方案",
        "steps": [],
        "code_examples": [],
        "best_practices": []
    }

    if "数据库" in problem_description.lower():
        solutions["steps"] = [
            "1. 分析需求，确定数据模型",
            "2. 设计数据库表结构",
            "3. 建立表间关系",
            "4. 编写SQL建表语句",
            "5. 测试数据库性能"
        ]
        solutions["code_examples"] = [
            "-- 示例建表语句",
            "CREATE TABLE users (",
            "  id INT PRIMARY KEY AUTO_INCREMENT,",
            "  username VARCHAR(50) NOT NULL,",
            "  email VARCHAR(100) UNIQUE",
            "  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP",
            ");"
        ]

    elif "python" in problem_description.lower() or "代码" in problem_description.lower():
        solutions["steps"] = [
            "1. 明确需求和功能规格",
            "2. 设计程序架构",
            "3. 编写核心功能代码",
            "4. 添加错误处理",
            "5. 编写单元测试",
            "6. 代码重构和优化"
        ]
        solutions["code_examples"] = [
            "# 示例Python代码结构",
            "class UserService:",
            "    def __init__(self, db_connection):",
            "        self.db = db_connection",
            "",
            "    def create_user(self, user_data):",
            "        # 实现用户创建逻辑",
            "        pass"
        ]

    return solutions


def _generate_ai_response(user_message: str, session: ChatSession) -> Dict[str, Any]:
    """生成 AI 回复"""
    message_lower = user_message.lower()

    # 检查上下文，基于历史消息提供更智能的回复
    context_messages = session.messages[-5:]  # 获取最近5条消息作为上下文

    # 智能意图识别
    intent = _analyze_intent(user_message, context_messages)

    # 根据意图生成回复
    if intent["type"] == "requirement_analysis":
        return _handle_requirement_analysis(user_message, intent, context_messages)
    elif intent["type"] == "database_design":
        return _handle_database_design(user_message, intent, context_messages)
    elif intent["type"] == "sql_generation":
        return _handle_sql_generation(user_message, intent, context_messages)
    elif intent["type"] == "code_generation":
        return _handle_code_generation(user_message, intent, context_messages)
    elif intent["type"] == "modification":
        return _handle_modification(user_message, intent, context_messages)
    elif intent["type"] == "optimization":
        return _handle_optimization(user_message, intent, context_messages)
    else:
        return _handle_general_inquiry(user_message, intent, context_messages)


def _analyze_intent(user_message: str, context_messages: list) -> Dict[str, Any]:
    """分析用户意图"""
    message_lower = user_message.lower()

    # 意图关键词匹配
    intent_keywords = {
        "requirement_analysis": ["需求", "分析", "业务", "场景", "描述", "我想", "需要"],
        "database_design": ["实体", "表", "字段", "设计", "结构", "关系"],
        "sql_generation": ["sql", "语句", "建表", "数据库", "mysql", "postgresql"],
        "code_generation": ["python", "代码", "api", "接口", "fastapi", "sqlalchemy"],
        "modification": ["修改", "变更", "添加", "删除", "更新", "调整"],
        "optimization": ["优化", "改进", "性能", "索引", "效率", "建议"]
    }

    # 计算意图匹配度
    intent_scores = {}
    for intent_type, keywords in intent_keywords.items():
        score = sum(1 for keyword in keywords if keyword in user_message or keyword in message_lower)
        intent_scores[intent_type] = score

    # 获取最高分的意图
    best_intent = max(intent_scores, key=intent_scores.get)
    confidence = intent_scores[best_intent] / len(intent_keywords[best_intent])

    # 检查上下文信息
    context_info = {
        "previous_topics": [],
        "has_project_context": False,
        "message_count": len(context_messages)
    }

    for msg in context_messages:
        if msg.role == "user":
            for intent_type, keywords in intent_keywords.items():
                if any(keyword in msg.content for keyword in keywords):
                    context_info["previous_topics"].append(intent_type)

    return {
        "type": best_intent if confidence > 0 else "general_inquiry",
        "confidence": confidence,
        "context": context_info
    }


def _analyze_intent_enhanced(message: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """增强的意图识别"""
    message_lower = message.lower()

    # 扩展的意图关键词匹配
    enhanced_keywords = {
        "coding_help": ["代码", "编程", "python", "java", "javascript", "bug", "错误", "调试", "函数", "类"],
        "database_question": ["数据库", "sql", "mysql", "postgresql", "查询", "表", "字段", "索引", "性能"],
        "architecture_advice": ["架构", "设计", "模式", "微服务", "分布式", "系统", "技术选型"],
        "learning_tutorial": ["学习", "教程", "如何", "怎么", "入门", "基础", "知识", "解释"],
        "problem_solving": ["解决", "问题", "挑战", "困难", "办法", "方案", "处理"],
        "code_review": ["审查", "review", "优化", "改进", "建议", "重构"],
        "tech_explanation": ["什么是", "解释", "原理", "作用", "为什么", "怎么样"],
        "requirement_analysis": ["需求", "分析", "业务", "场景", "描述", "我想", "需要"],
        "database_design": ["实体", "表", "字段", "设计", "结构", "关系"],
        "sql_generation": ["sql", "语句", "建表", "数据库", "mysql", "postgresql"],
        "code_generation": ["python", "代码", "api", "接口", "fastapi", "sqlalchemy"],
        "modification": ["修改", "变更", "添加", "删除", "更新", "调整"],
        "optimization": ["优化", "改进", "性能", "索引", "效率", "建议"]
    }

    # 计算增强的意图匹配度
    intent_scores = {}
    for intent_type, keywords in enhanced_keywords.items():
        score = sum(1 for keyword in keywords if keyword in message or keyword in message_lower)
        intent_scores[intent_type] = score

    # 基于问题特征增强识别
    if "?" in message or any(q in message_lower for q in ["什么", "如何", "为什么", "怎么", "哪里"]):
        intent_scores["learning_tutorial"] = intent_scores.get("learning_tutorial", 0) + 2

    if "帮我" in message_lower or "请" in message_lower:
        intent_scores["problem_solving"] = intent_scores.get("problem_solving", 0) + 1

    # 获取最高分的意图
    if intent_scores:
        best_intent = max(intent_scores, key=intent_scores.get)
        max_score = intent_scores[best_intent]
        confidence = min(max_score / 5, 1.0)  # 归一化置信度
    else:
        best_intent = "general_inquiry"
        confidence = 0.1

    return {
        "type": best_intent,
        "confidence": confidence,
        "keywords_found": [k for k in enhanced_keywords.get(best_intent, []) if k in message or k in message_lower]
    }


async def _handle_coding_help(message: str, intent: Dict, context: Optional[Dict] = None) -> Dict[str, Any]:
    """处理编程帮助请求"""
    response = {
        "content": "我可以帮您解决编程问题！🔧",
        "suggestions": [
            "提供具体的错误信息，我可以帮您调试",
            "分享代码片段，我可以提供优化建议",
            "询问特定技术问题，我会详细解答"
        ],
        "actions": [
            {"type": "code_analysis", "label": "代码分析", "description": "分析您的代码并提供建议"},
            {"type": "debug_help", "label": "调试帮助", "description": "帮您找出并修复代码错误"}
        ],
        "related_topics": ["Python最佳实践", "常见编程错误", "代码优化技巧"]
    }

    if "python" in message.lower():
        response["content"] += "\n\nPython 是我最擅长的语言之一！无论是 Web 开发、数据分析还是自动化脚本，我都能提供专业建议。"
    elif "错误" in message.lower() or "bug" in message.lower():
        response["content"] += "\n\n看到您遇到了错误，请把错误信息和相关代码分享给我，我会帮您分析和解决。"

    return response


async def _handle_database_question(message: str, intent: Dict, context: Optional[Dict] = None) -> Dict[str, Any]:
    """处理数据库相关问题"""
    return {
        "content": "数据库设计和管理是我的专长！💾\n\n我可以帮您：\n• 设计优化的数据库结构\n• 编写高效的SQL查询\n• 解决性能问题\n• 选择合适的技术方案",
        "suggestions": [
            "分享您的数据库设计需求",
            "询问SQL查询优化技巧",
            "了解数据库最佳实践"
        ],
        "actions": [
            {"type": "sql_generation", "label": "SQL生成", "description": "根据需求生成SQL代码"},
            {"type": "db_optimization", "label": "性能优化", "description": "分析和优化数据库性能"}
        ],
        "related_topics": ["数据库设计原则", "SQL优化技巧", "索引策略", "事务处理"]
    }


async def _handle_learning_tutorial(message: str, intent: Dict, context: Optional[Dict] = None) -> Dict[str, Any]:
    """处理学习教程请求"""
    return {
        "content": "学习新技术是成长的关键！📚\n\n我可以为您提供：\n• 循序渐进的学习路径\n• 实践项目和示例代码\n• 重要概念的深入解释\n• 常见问题的解决方案",
        "suggestions": [
            "告诉我您想学习什么技术",
            "询问学习路径推荐",
            "获取项目实践建议"
        ],
        "actions": [
            {"type": "learning_path", "label": "学习路径", "description": "为您定制学习计划"},
            {"type": "project_tutorial", "label": "项目教程", "description": "提供实际项目练习"}
        ],
        "related_topics": ["编程基础", "系统设计", "最佳实践", "工具使用"]
    }


async def _handle_general_inquiry_enhanced(message: str, intent: Dict, context: Optional[Dict] = None) -> Dict[str, Any]:
    """增强的通用查询处理"""
    return {
        "content": """🤖 您好！我是您的智能技术助手，具备以下专业能力：

🎯 核心专长：
• 💻 编程开发 - Python/Java/JavaScript/SQL
• 🗄️ 数据库设计 - 架构设计、性能优化
• 🏗️ 系统架构 - 微服务、分布式系统
• 🔧 问题解决 - 技术难题、代码调试
• 📚 知识分享 - 最佳实践、新技术趋势

💡 我可以：
1. 回答技术问题和概念解释
2. 提供代码编写和优化建议
3. 分析和解决系统架构问题
4. 推荐学习路径和技术方案
5. 进行代码审查和性能优化

请告诉我您具体需要什么帮助，我会为您提供最专业和实用的建议！""",
        "suggestions": [
            "询问具体的编程问题",
            "讨论系统架构设计",
            "寻求学习建议",
            "请求代码审查",
            "了解最佳实践"
        ],
        "actions": [
            {"type": "tech_consultation", "label": "技术咨询", "description": "提供专业技术咨询"},
            {"type": "problem_solving", "label": "问题解决", "description": "帮您解决技术难题"}
        ],
        "related_topics": ["编程技术", "系统设计", "数据库", "架构模式", "开发工具"]
    }


@router.post("/quick-chat")
async def quick_chat(request: MessageRequest):
    """快速聊天接口 - 立即可用"""
    try:
        message = request.message
        message_lower = message.lower()

        # 智能意图识别和回复
        if any(word in message_lower for word in ["学习", "教程", "如何", "怎么", "入门"]):
            response = """🤖 欢迎使用学习助手！

📚 我可以帮助您学习：
• Python编程 - 从基础到高级
• 数据库设计 - MySQL, PostgreSQL
• Web开发 - FastAPI, Django
• 系统架构 - 微服务, 分布式
• 最佳实践 - 代码规范, 性能优化

💡 学习建议：
1. 明确学习目标
2. 制定学习计划
3. 多做实际项目
4. 持续练习和总结

请告诉我您想学习什么，我会为您定制学习路径！"""

        elif any(word in message_lower for word in ["数据库", "sql", "表", "查询", "优化"]):
            response = """🗄️ 我是您的数据库设计专家！

💪 我的专长：
• 数据库架构设计
• SQL查询优化
• 索引策略制定
• 性能调优建议
• 数据迁移方案

🎯 解决方案：
1. 需求分析 → 实体识别
2. 架构设计 → 表结构规划
3. SQL实现 → 高效查询
4. 性能优化 → 索引配置

请描述您的数据库需求，我会提供专业的解决方案！"""

        elif any(word in message_lower for word in ["代码", "编程", "python", "bug", "错误", "调试"]):
            response = """🐍 Python编程助手为您服务！

💻 我可以帮您：
• 编写高质量的Python代码
• 调试和修复bug
• 代码重构和优化
• 最佳实践指导
• 架构设计建议

🔧 解决方案：
1. 问题分析 → 根本原因定位
2. 代码实现 → 高质量编码
3. 测试验证 → 确保稳定性
4. 优化改进 → 持续提升

请分享您的代码或描述问题，我会提供专业帮助！"""

        elif any(word in message_lower for word in ["系统", "架构", "设计", "微服务", "分布式"]):
            response = """🏗️ 系统架构专家为您服务！

🎯 架构设计专长：
• 微服务架构设计
• 分布式系统规划
• 技术选型建议
• 性能和扩展性设计
• 容错和高可用

📋 设计原则：
1. 模块化 → 高内聚低耦合
2. 可扩展 → 水平扩展能力
3. 高可用 → 故障恢复机制
4. 安全性 → 数据保护和权限

请描述您的系统需求，我会提供专业的架构建议！"""

        else:
            response = """🤖 您好！我是您的全能AI技术助手！

🎯 我的核心能力：
• 📚 学习指导 - 编程、数据库、架构等
• 🗄️ 数据库专家 - 设计、优化、SQL
• 🐍 编程助手 - Python、调试、优化
• 🏗️ 架构设计 - 系统规划、技术选型
• 💡 问题解决 - 技术难题、最佳实践

💡 开始方式：
• "帮我学习Python"
• "设计一个用户数据库"
• "如何优化这个查询"
• "我的代码有bug怎么办"
• "微服务架构怎么设计"

请告诉我您具体需要什么帮助，我会提供最专业的解决方案！"""

        return {
            "success": True,
            "response": response,
            "suggestions": ["Python编程", "数据库设计", "系统架构", "学习指导", "问题解决"],
            "actions": [{"type": "continue_chat", "label": "继续对话", "description": "继续与AI助手交流"}]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"聊天失败: {str(e)}")


def _handle_requirement_analysis(message: str, intent: Dict, context: list) -> Dict[str, Any]:
    """处理需求分析"""
    return {
        "content": f"我来帮您分析业务需求！基于您的描述：{message}\n\n让我为您提取关键信息：\n\n🔍 **识别的业务对象**：用户、商品、订单等\n📋 **核心功能**：增删改查、状态管理\n🔗 **数据关系**：一对多、多对多关系\n\n接下来我可以：\n• 创建详细的 E-R 关系图\n• 设计完整的数据库表结构\n• 生成可执行的 SQL 语句\n• 创建 Python 应用原型",
        "suggestions": [
            "生成 E-R 关系图",
            "设计数据库表结构",
            "创建 Python 代码",
            "分析更多业务场景"
        ],
        "actions": [
            {"type": "generate_er", "label": "生成E-R图", "description": "基于需求创建实体关系图"},
            {"type": "generate_schema", "label": "设计表结构", "description": "创建数据库表结构设计"}
        ]
    }


def _handle_database_design(message: str, intent: Dict, context: list) -> Dict[str, Any]:
    """处理数据库设计"""
    return {
        "content": f"针对数据库设计，我建议遵循最佳实践：\n\n🏗️ **表结构设计**\n• 每个表都应有主键（id字段）\n• 添加 created_at 和 updated_at 时间戳\n• 使用合适的数据类型和长度\n• 为字段添加清晰的注释\n\n🔗 **关系设计**\n• 外键关联保证数据完整性\n• 适当的索引提升查询性能\n• 考虑数据的扩展性和灵活性\n\n对于您提到的设计需求，我可以生成具体的实现方案。",
        "suggestions": [
            "生成完整的建表SQL",
            "添加外键关系定义",
            "创建索引优化建议",
            "设计数据迁移方案"
        ],
        "actions": [
            {"type": "generate_sql", "label": "生成SQL", "description": "创建完整的建表语句"},
            {"type": "analyze_design", "label": "分析设计", "description": "提供设计优化建议"}
        ]
    }


def _handle_sql_generation(message: str, intent: Dict, context: list) -> Dict[str, Any]:
    """处理SQL生成"""
    return {
        "content": "我可以为您生成完整的生产级 SQL 代码！\n\n📝 **包含内容**\n• 完整的 CREATE TABLE 语句\n• 主键、外键、唯一约束\n• 自动索引和性能优化\n• 详细的字段注释\n• 数据库兼容性说明\n\n🚀 **额外功能**\n• 测试数据生成脚本\n• 数据库迁移脚本\n• 性能分析报告\n• 安全检查建议",
        "suggestions": [
            "生成MySQL建表语句",
            "添加PostgreSQL优化",
            "创建测试数据",
            "生成索引建议"
        ],
        "actions": [
            {"type": "generate_mysql", "label": "MySQL版", "description": "生成MySQL兼容的SQL"},
            {"type": "generate_postgresql", "label": "PostgreSQL版", "description": "生成PostgreSQL兼容的SQL"}
        ]
    }


def _handle_code_generation(message: str, intent: Dict, context: list) -> Dict[str, Any]:
    """处理代码生成"""
    return {
        "content": "我将为您创建完整的企业级 Python 应用！\n\n🏗️ **技术栈**\n• **FastAPI** - 现代、高性能的Web框架\n• **SQLAlchemy** - 强大的ORM框架\n• **Pydantic** - 数据验证和序列化\n• **Alembic** - 数据库迁移工具\n\n📦 **生成内容**\n• RESTful API 接口\n• 数据库操作模型\n• 业务逻辑层\n• 错误处理和日志\n• API文档自动生成\n• Docker部署配置",
        "suggestions": [
            "生成完整的Web应用",
            "添加用户认证功能",
            "创建API文档",
            "配置数据库连接"
        ],
        "actions": [
            {"type": "generate_full_app", "label": "完整应用", "description": "生成完整的企业级应用"},
            {"type": "generate_api_only", "label": "仅API", "description": "只生成API接口代码"}
        ]
    }


def _handle_modification(message: str, intent: Dict, context: list) -> Dict[str, Any]:
    """处理修改需求"""
    return {
        "content": "我来帮您进行数据库设计的修改和迭代！\n\n🔄 **修改类型**\n• 添加新字段和表\n• 修改现有字段类型\n• 删除不再需要的组件\n• 重构表结构关系\n\n⚡ **迭代优势**\n• 向后兼容性保证\n• 平滑数据迁移方案\n• 版本控制和回滚\n• 影响分析和风险评估\n\n请告诉我具体要修改的内容，我会提供安全的变更方案。",
        "suggestions": [
            "添加用户认证字段",
            "优化订单表结构",
            "增加日志记录表",
            "修改数据类型定义"
        ],
        "actions": [
            {"type": "safe_migration", "label": "安全迁移", "description": "生成安全的数据库迁移脚本"},
            {"type": "impact_analysis", "label": "影响分析", "description": "分析修改的影响范围"}
        ]
    }


def _handle_optimization(message: str, intent: Dict, context: list) -> Dict[str, Any]:
    """处理优化需求"""
    return {
        "content": "让我为您提供专业的数据库优化建议！\n\n⚡ **性能优化**\n• 智能索引推荐\n• 查询语句优化\n• 表结构调整建议\n• 缓存策略设计\n\n📊 **监控分析**\n• 慢查询检测\n• 索引使用分析\n• 存储空间优化\n• 并发性能调优\n\n我会基于您的具体使用场景提供定制化的优化方案。",
        "suggestions": [
            "分析查询性能",
            "优化索引设计",
            "改进表结构",
            "添加缓存策略"
        ],
        "actions": [
            {"type": "performance_analysis", "label": "性能分析", "description": "分析数据库性能瓶颈"},
            {"type": "optimization_plan", "label": "优化方案", "description": "制定详细的优化计划"}
        ]
    }


def _handle_general_inquiry(message: str, intent: Dict, context: list) -> Dict[str, Any]:
    """处理一般询问"""
    return {
        "content": "🤖 **欢迎使用 WisdomSQL 智能助手！**\n\n我是专业的数据库设计和应用开发助手，可以帮您：\n\n📊 **需求分析** - 从自然语言中提取业务需求\n🎯 **E-R 建模** - 自动生成实体关系图\n💾 **SQL 生成** - 创建可执行的建表语句\n🐍 **代码生成** - 生成 Python 应用原型\n🔄 **迭代优化** - 支持需求变更和修改\n🚀 **性能调优** - 数据库性能分析和优化\n\n💡 **使用提示**：\n• 用自然语言描述您的需求\n• 我会理解上下文并提供连贯的建议\n• 支持交互式修正和完善\n• 可以随时调整方向和需求\n\n请告诉我您想要做什么，我会为您提供专业的解决方案！",
        "suggestions": [
            "分析我的业务需求",
            "设计数据库表结构",
            "生成 Python 应用代码",
            "优化现有数据库设计",
            "创建 E-R 关系图"
        ],
        "actions": [
            {"type": "quick_analysis", "label": "快速分析", "description": "快速分析您的需求"},
            {"type": "show_examples", "label": "查看示例", "description": "查看成功案例和模板"}
        ]
    }