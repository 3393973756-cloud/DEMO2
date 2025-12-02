"""
简单高效的AI助手
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List
import json
from datetime import datetime

router = APIRouter()

class ChatRequest(BaseModel):
    message: str
    session_id: str = None

class ChatResponse(BaseModel):
    response: str
    suggestions: List[str] = []
    actions: List[Dict[str, Any]] = []
    session_id: str = None

# 简单的会话存储
sessions = {}

def get_ai_response(message: str, session_id: str = None) -> Dict[str, Any]:
    """获取AI回复"""
    message_lower = message.lower()

    # 意图识别
    if any(word in message_lower for word in ["学习", "教程", "如何", "怎么"]):
        return {
            "response": """🤖 欢迎使用学习助手！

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

请告诉我您想学习什么，我会为您定制学习路径！""",
            "suggestions": ["Python入门指南", "数据库设计教程", "Web开发实战", "系统架构学习"],
            "actions": [
                {"type": "learning_path", "label": "制定学习计划", "description": "为您创建个性化学习路径"}
            ]
        }

    elif any(word in message_lower for word in ["数据库", "sql", "表", "查询", "优化"]):
        return {
            "response": """🗄️ 我是您的数据库设计专家！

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

请描述您的数据库需求，我会提供专业的解决方案！""",
            "suggestions": ["生成数据库设计", "SQL查询优化", "性能调优建议", "索引策略"],
            "actions": [
                {"type": "database_design", "label": "设计数据库", "description": "为您设计完整的数据库架构"}
            ]
        }

    elif any(word in message_lower for word in ["代码", "编程", "python", "bug", "错误", "调试"]):
        return {
            "response": """🐍 Python编程助手为您服务！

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

请分享您的代码或描述问题，我会提供专业帮助！""",
            "suggestions": ["代码审查", "调试帮助", "性能优化", "重构建议"],
            "actions": [
                {"type": "code_help", "label": "代码助手", "description": "提供编程帮助和代码优化"}
            ]
        }

    elif any(word in message_lower for word in ["系统", "架构", "设计", "微服务", "分布式"]):
        return {
            "response": """🏗️ 系统架构专家为您服务！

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

请描述您的系统需求，我会提供专业的架构建议！""",
            "suggestions": ["微服务设计", "系统架构规划", "技术选型", "性能优化"],
            "actions": [
                {"type": "architecture_help", "label": "架构设计", "description": "提供系统架构设计方案"}
            ]
        }

    else:
        return {
            "response": """🤖 您好！我是您的全能AI技术助手！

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

请告诉我您具体需要什么帮助，我会提供最专业的解决方案！""",
            "suggestions": ["学习Python", "数据库设计", "编程帮助", "架构设计", "问题解决"],
            "actions": [
                {"type": "general_help", "label": "综合咨询", "description": "提供全方位技术咨询服务"}
            ]
        }

@router.post("/chat", response_model=ChatResponse)
async def ai_chat(request: ChatRequest):
    """AI聊天接口"""
    try:
        # 创建或获取会话
        if not request.session_id:
            request.session_id = f"session_{datetime.now().strftime('%Y%m%d%H%M%S')}"

        if request.session_id not in sessions:
            sessions[request.session_id] = {
                "created_at": datetime.now(),
                "messages": []
            }

        # 记录用户消息
        sessions[request.session_id]["messages"].append({
            "type": "user",
            "content": request.message,
            "timestamp": datetime.now()
        })

        # 获取AI回复
        ai_response = get_ai_response(request.message, request.session_id)

        # 记录AI回复
        sessions[request.session_id]["messages"].append({
            "type": "assistant",
            "content": ai_response["response"],
            "timestamp": datetime.now()
        })

        return ChatResponse(
            response=ai_response["response"],
            suggestions=ai_response.get("suggestions", []),
            actions=ai_response.get("actions", []),
            session_id=request.session_id
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI聊天失败: {str(e)}")

@router.get("/chat/{session_id}/history")
async def get_chat_history(session_id: str):
    """获取聊天历史"""
    try:
        if session_id not in sessions:
            raise HTTPException(status_code=404, detail="会话不存在")

        return {
            "session_id": session_id,
            "messages": sessions[session_id]["messages"],
            "created_at": sessions[session_id]["created_at"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取历史失败: {str(e)}")

@router.delete("/chat/{session_id}")
async def delete_session(session_id: str):
    """删除会话"""
    try:
        if session_id in sessions:
            del sessions[session_id]
            return {"success": True, "message": "会话已删除"}
        else:
            raise HTTPException(status_code=404, detail="会话不存在")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除会话失败: {str(e)}")

@router.get("/chat/sessions")
async def list_sessions():
    """列出所有会话"""
    try:
        session_list = []
        for session_id, session_data in sessions.items():
            session_list.append({
                "session_id": session_id,
                "created_at": session_data["created_at"],
                "message_count": len(session_data["messages"]),
                "last_message": session_data["messages"][-1]["content"] if session_data["messages"] else ""
            })

        return {"sessions": session_list}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取会话列表失败: {str(e)}")