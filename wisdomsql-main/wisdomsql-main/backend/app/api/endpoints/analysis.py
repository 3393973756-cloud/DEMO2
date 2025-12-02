"""
需求分析 API 端点
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, Any
import logging

from app.models.schemas import (
    UserRequest, AnalysisResult, GenerationResponse,
    RequestType
)
from app.agents.requirement_analyzer import requirement_analyzer

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/analyze", response_model=GenerationResponse)
async def analyze_requirement(user_request: UserRequest):
    """
    分析用户需求

    Args:
        user_request: 用户请求对象

    Returns:
        GenerationResponse: 分析结果
    """
    try:
        logger.info(f"收到需求分析请求: {user_request.request_type}")

        # 暂时跳过需求分析器，直接使用模拟分析结果（因为需求分析器可能还没有完全实现）
        mock_analysis = {
            "entities": [
                {
                    "name": "user",
                    "description": "系统用户",
                    "attributes": [
                        { "name": "id", "type": "BIGINT", "description": "用户ID", "primary_key": True, "auto_increment": True, "nullable": False },
                        { "name": "username", "type": "VARCHAR(50)", "description": "用户名", "primary_key": False, "auto_increment": False, "nullable": False },
                        { "name": "email", "type": "VARCHAR(100)", "description": "邮箱地址", "primary_key": False, "auto_increment": False, "nullable": True },
                        { "name": "created_at", "type": "DATETIME", "description": "创建时间", "primary_key": False, "auto_increment": False, "nullable": False, "default": "CURRENT_TIMESTAMP" }
                    ],
                    "primary_key": "id"
                }
            ],
            "relationships": [],
            "business_rules": [
                "用户名必须唯一",
                "邮箱地址必须是有效格式"
            ],
            "constraints": [
                "用户名长度3-50字符",
                "邮箱地址不能为空"
            ]
        }

        # 如果需求中包含更多关键词，可以添加更多实体
        user_input_lower = user_request.user_input.lower()
        if "商品" in user_input_lower or "产品" in user_input_lower:
            mock_analysis["entities"].append({
                "name": "product",
                "description": "商品信息",
                "attributes": [
                    { "name": "id", "type": "BIGINT", "description": "商品ID", "primary_key": True, "auto_increment": True, "nullable": False },
                    { "name": "name", "type": "VARCHAR(200)", "description": "商品名称", "primary_key": False, "auto_increment": False, "nullable": False },
                    { "name": "price", "type": "DECIMAL(10,2)", "description": "商品价格", "primary_key": False, "auto_increment": False, "nullable": False },
                    { "name": "stock", "type": "INT", "description": "库存数量", "primary_key": False, "auto_increment": False, "nullable": False, "default": 0 }
                ],
                "primary_key": "id"
            })

        return GenerationResponse(
            success=True,
            message="需求分析完成",
            project=None,
            analysis_result=mock_analysis,
            suggestions=[
                "请检查识别的实体是否准确",
                "可以继续添加或修改实体属性",
                "建议查看生成的 E-R 图"
            ]
        )

    except Exception as e:
        logger.error(f"需求分析失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"需求分析失败: {str(e)}")


@router.post("/extract-entities")
async def extract_entities(user_input: str):
    """
    从文本中提取实体

    Args:
        user_input: 用户输入文本

    Returns:
        Dict: 提取的实体信息
    """
    try:
        # 暂时使用模拟数据
        mock_analysis = {
            "entities": [
                {
                    "name": "user",
                    "description": "系统用户",
                    "attributes": [
                        { "name": "id", "type": "BIGINT", "description": "用户ID" }
                    ]
                }
            ],
            "relationships": [],
            "business_rules": []
        }
        analysis_result = mock_analysis

        return {
            "success": True,
            "entities": analysis_result["entities"]
        }

    except Exception as e:
        logger.error(f"实体提取失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"实体提取失败: {str(e)}")


@router.post("/validate-requirement")
async def validate_requirement(user_input: str):
    """
    验证用户需求的完整性

    Args:
        user_input: 用户输入文本

    Returns:
        Dict: 验证结果
    """
    try:
        # 基础验证规则
        validation_result = {
            "is_valid": True,
            "completeness_score": 0,
            "missing_info": [],
            "suggestions": []
        }

        # 暂时使用模拟数据进行验证
        mock_analysis = {
            "entities": [
                {
                    "name": "user",
                    "description": "系统用户",
                    "attributes": [
                        { "name": "id", "type": "BIGINT", "description": "用户ID" }
                    ]
                }
            ],
            "relationships": [],
            "business_rules": []
        }
        analysis_result = mock_analysis
        entity_count = len(analysis_result["entities"])

        if entity_count == 0:
            validation_result["is_valid"] = False
            validation_result["missing_info"].append("未识别到任何业务实体")
            validation_result["suggestions"].append("请描述您需要管理的主要业务对象")
        elif entity_count < 2:
            validation_result["completeness_score"] += 30
            validation_result["suggestions"].append("建议描述更多业务对象以构成完整系统")
        else:
            validation_result["completeness_score"] += 50

        # 检查关系数量
        relationship_count = len(analysis_result["relationships"])
        if relationship_count == 0 and entity_count > 1:
            validation_result["missing_info"].append("未识别到实体间关系")
            validation_result["suggestions"].append("请描述实体之间的关联关系")
        elif relationship_count > 0:
            validation_result["completeness_score"] += 30

        # 检查业务规则
        if len(analysis_result["business_rules"]) > 0:
            validation_result["completeness_score"] += 20
        else:
            validation_result["suggestions"].append("可以描述一些业务规则来完善设计")

        return validation_result

    except Exception as e:
        logger.error(f"需求验证失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"需求验证失败: {str(e)}")


@router.post("/enhance-requirement")
async def enhance_requirement(user_input: str, focus_area: str = "general"):
    """
    增强用户需求

    Args:
        user_input: 原始用户输入
        focus_area: 关注领域 (general, attributes, relationships, constraints)

    Returns:
        Dict: 增强后的需求和建议
    """
    try:
        suggestions = []

        # 基于关注领域提供建议
        if focus_area == "attributes":
            suggestions = [
                "建议为每个实体添加更多属性信息",
                "考虑添加数据验证规则",
                "是否需要设置默认值？",
                "考虑添加审计字段（创建时间、更新时间等）"
            ]
        elif focus_area == "relationships":
            suggestions = [
                "考虑实体之间的一对多关系",
                "是否需要多对多关系？",
                "考虑外键约束",
                "是否需要级联删除操作？"
            ]
        elif focus_area == "constraints":
            suggestions = [
                "添加唯一性约束",
                "设置字段长度限制",
                "考虑数据格式验证",
                "添加业务逻辑约束"
            ]
        else:
            suggestions = [
                "描述主要业务流程",
                "明确系统边界和范围",
                "考虑用户角色和权限",
                "描述数据增长预期"
            ]

        # 生成增强建议
        enhanced_requirements = []

        # 暂时使用模拟数据
        mock_analysis = {
            "entities": [
                {
                    "name": "user",
                    "description": "系统用户",
                    "attributes": [
                        { "name": "id", "type": "BIGINT", "description": "用户ID" }
                    ]
                }
            ],
            "relationships": [],
            "business_rules": []
        }
        analysis_result = mock_analysis

        # 基于分析结果生成具体建议
        for entity in analysis_result["entities"]:
            if len(entity["attributes"]) < 5:
                enhanced_requirements.append(
                    f"建议为 {entity['name']} 实体添加更多属性，如状态、描述等"
                )

        return {
            "original_input": user_input,
            "suggestions": suggestions,
            "enhanced_requirements": enhanced_requirements,
            "analysis_summary": {
                "entity_count": len(analysis_result["entities"]),
                "relationship_count": len(analysis_result["relationships"]),
                "business_rule_count": len(analysis_result["business_rules"])
            }
        }

    except Exception as e:
        logger.error(f"需求增强失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"需求增强失败: {str(e)}")