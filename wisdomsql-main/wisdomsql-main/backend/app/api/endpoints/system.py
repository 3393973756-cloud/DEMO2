"""
系统 API 端点
"""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str
    service: str = "WisdomSQL"
    version: str = "1.0.0"
    timestamp: str


class SystemInfoResponse(BaseModel):
    """系统信息响应"""
    message: str
    version: str
    docs: str
    api_version: str = "v1"


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    API 健康检查

    Returns:
        HealthResponse: 系统健康状态
    """
    from datetime import datetime

    try:
        # 这里可以添加更详细的健康检查逻辑
        # 比如检查数据库连接、AI服务状态等

        return HealthResponse(
            status="healthy",
            timestamp=datetime.now().isoformat()
        )
    except Exception as e:
        logger.error(f"健康检查失败: {str(e)}")
        raise Exception("服务不健康")


@router.get("/info", response_model=SystemInfoResponse)
async def get_system_info():
    """
    获取系统信息

    Returns:
        SystemInfoResponse: 系统基本信息
    """
    return SystemInfoResponse(
        message="Welcome to WisdomSQL - 智能数据库设计助手",
        version="1.0.0",
        docs="/docs"
    )


@router.get("/ping")
async def ping():
    """
    简单的连通性测试

    Returns:
        Dict: pong 响应
    """
    return {"message": "pong", "status": "ok"}