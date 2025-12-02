"""
项目管理 API 端点
"""

from fastapi import APIRouter, HTTPException
from typing import List, Optional
import uuid
from datetime import datetime

from app.models.schemas import (
    Project, UserRequest, GenerationResponse
)

router = APIRouter()

# 内存存储（实际应用中应该使用数据库）
projects_storage = {}

@router.post("/", response_model=GenerationResponse)
async def create_project(user_request: UserRequest):
    """
    创建新项目

    Args:
        user_request: 用户请求

    Returns:
        GenerationResponse: 创建结果
    """
    try:
        project_id = str(uuid.uuid4())

        project = Project(
            id=project_id,
            name=f"项目_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            description=user_request.user_input,
            user_request=user_request
        )

        projects_storage[project_id] = project

        return GenerationResponse(
            success=True,
            message="项目创建成功",
            project=project
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"项目创建失败: {str(e)}")


@router.get("/", response_model=List[Project])
async def list_projects():
    """获取项目列表"""
    return list(projects_storage.values())


@router.get("/{project_id}", response_model=Project)
async def get_project(project_id: str):
    """获取项目详情"""
    if project_id not in projects_storage:
        raise HTTPException(status_code=404, detail="项目不存在")

    return projects_storage[project_id]


@router.put("/{project_id}", response_model=Project)
async def update_project(project_id: str, project_update: dict):
    """更新项目"""
    if project_id not in projects_storage:
        raise HTTPException(status_code=404, detail="项目不存在")

    project = projects_storage[project_id]

    # 更新允许的字段
    if "name" in project_update:
        project.name = project_update["name"]
    if "description" in project_update:
        project.description = project_update["description"]

    project.updated_at = datetime.now()

    return project


@router.delete("/{project_id}")
async def delete_project(project_id: str):
    """删除项目"""
    if project_id not in projects_storage:
        raise HTTPException(status_code=404, detail="项目不存在")

    del projects_storage[project_id]

    return {"success": True, "message": "项目删除成功"}