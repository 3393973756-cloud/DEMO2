"""
E-R 模型生成 API 端点
"""

from fastapi import APIRouter, HTTPException
from app.models.schemas import ERModel, Entity, Relationship

router = APIRouter()

@router.post("/generate", response_model=ERModel)
async def generate_er_model(entities: list, relationships: list, name: str = "数据库设计"):
    """
    生成 E-R 模型

    Args:
        entities: 实体列表
        relationships: 关系列表
        name: 模型名称

    Returns:
        ERModel: 生成的 E-R 模型
    """
    try:
        # 转换为模型对象
        model_entities = [Entity(**entity) for entity in entities]
        model_relationships = [Relationship(**rel) for rel in relationships]

        # 生成 Mermaid 图表
        mermaid_diagram = _generate_mermaid_diagram(model_entities, model_relationships)

        er_model = ERModel(
            name=name,
            description=f"基于需求分析生成的 E-R 模型，包含 {len(entities)} 个实体",
            entities=model_entities,
            relationships=model_relationships,
            mermaid_diagram=mermaid_diagram
        )

        return er_model

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"E-R 模型生成失败: {str(e)}")


def _generate_mermaid_diagram(entities: list[Entity], relationships: list[Relationship]) -> str:
    """生成 Mermaid E-R 图表"""
    diagram_lines = ["erDiagram"]

    # 添加实体
    for entity in entities:
        attributes_str = ""
        for attr in entity.attributes:
            attr_name = attr.get("name", "")
            attr_type = attr.get("type", "")
            is_pk = attr.get("primary_key", False)

            if is_pk:
                attributes_str += f"\n    {attr_name} {attr_type} PK"
            else:
                attributes_str += f"\n    {attr_name} {attr_type}"

        diagram_lines.append(f"    {entity.name} {{ {attributes_str}\n  }}")

    # 添加关系
    for rel in relationships:
        if rel.relationship_type == "one-to-many":
            diagram_lines.append(f"    {rel.source_entity} ||--o{{ {rel.target_entity}")
        elif rel.relationship_type == "many-to-many":
            diagram_lines.append(f"    {rel.source_entity} }}|--|{{ {rel.target_entity}")
        elif rel.relationship_type == "one-to-one":
            diagram_lines.append(f"    {rel.source_entity} ||--|| {rel.target_entity}")

    return "\n".join(diagram_lines)


@router.post("/validate")
async def validate_er_model(er_model: ERModel):
    """
    验证 E-R 模型

    Args:
        er_model: E-R 模型

    Returns:
        Dict: 验证结果
    """
    try:
        validation_result = {
            "is_valid": True,
            "errors": [],
            "warnings": [],
            "suggestions": []
        }

        # 检查实体
        if not er_model.entities:
            validation_result["is_valid"] = False
            validation_result["errors"].append("E-R 模型必须包含至少一个实体")

        # 检查每个实体的主键
        for entity in er_model.entities:
            has_primary_key = any(
                attr.get("primary_key", False)
                for attr in entity.attributes
            )
            if not has_primary_key:
                validation_result["warnings"].append(
                    f"实体 '{entity.name}' 缺少主键"
                )

        # 检查关系
        entity_names = {entity.name for entity in er_model.entities}
        for rel in er_model.relationships:
            if rel.source_entity not in entity_names:
                validation_result["errors"].append(
                    f"关系源实体 '{rel.source_entity}' 不存在"
                )
            if rel.target_entity not in entity_names:
                validation_result["errors"].append(
                    f"关系目标实体 '{rel.target_entity}' 不存在"
                )

        # 提供优化建议
        if len(er_model.entities) > 10:
            validation_result["suggestions"].append(
                "实体数量较多，考虑是否可以进行模块拆分"
            )

        return validation_result

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"E-R 模型验证失败: {str(e)}")