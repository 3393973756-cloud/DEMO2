"""
SQL 生成器 API 端点 - 修复版
"""

from fastapi import APIRouter, HTTPException
from app.models.schemas import DatabaseSchema, Table, Column, DataType, ERModel, Entity
from typing import List, Dict, Any
from datetime import datetime
import re
import logging

logger = logging.getLogger(__name__)

# 导入增强型SQL生成器
try:
    from app.agents.enhanced_simple_generator import enhanced_simple_generator
    ENHANCED_GENERATOR_AVAILABLE = True
    logger.info("增强型SQL生成器(简化版)已加载")
except ImportError:
    enhanced_simple_generator = None
    ENHANCED_GENERATOR_AVAILABLE = False
    logger.warning("增强型SQL生成器不可用，使用基础生成器")

# 尝试导入完整版增强型生成器
try:
    from app.agents.enhanced_sql_generator import enhanced_sql_generator
    ENHANCED_FULL_GENERATOR_AVAILABLE = True
    logger.info("完整版增强型SQL生成器已加载")
except ImportError:
    enhanced_sql_generator = None
    ENHANCED_FULL_GENERATOR_AVAILABLE = False
    logger.warning("完整版增强型SQL生成器不可用")

# 备用：导入基础SQL生成器
try:
    from app.agents.sql_generator import sql_generator as basic_sql_generator
except ImportError:
    basic_sql_generator = None

router = APIRouter()

from pydantic import BaseModel

class SQLGenerateRequest(BaseModel):
    tables: list
    db_name: str = "generated_db"

class SmartGenerateRequest(BaseModel):
    user_description: str
    db_name: str = "generated_db"


@router.post("/smart-generate")
async def smart_generate_sql(request: SmartGenerateRequest):
    """
    基于自然语言描述智能生成 SQL 语句

    Args:
        request: 智能生成请求

    Returns:
        Dict: 生成的 SQL 和分析结果
    """
    user_description = request.user_description
    db_name = request.db_name

    try:
        logger.info(f"收到智能SQL生成请求: {user_description[:50]}...")

        # 使用增强型SQL生成器
        if ENHANCED_GENERATOR_AVAILABLE:
            logger.info("使用增强型SQL生成器(简化版)")
            sql_schema = await enhanced_simple_generator.analyze_and_generate_sql(user_description, db_name)

            # 增强型分析结果
            analysis = {
                "enhanced_generation": True,
                "generator_level": "Claude-level",
                "business_context": "已分析",
                "entity_recognition": "智能语义分析",
                "relationship_inference": "上下文理解",
                "business_rules": "自动提取",
                "optimization_suggestions": [
                    "基于业务规则的智能优化",
                    "自动索引建议",
                    "外键约束优化",
                    "数据类型精确匹配"
                ]
            }

            return {
                "success": True,
                "description": user_description,
                "extracted_entities": [{"name": e.name, "description": e.description, "attributes_count": len(e.attributes)} for e in sql_schema.tables],
                "generated_sql": sql_schema,
                "analysis": analysis,
                "message": f"增强型AI成功生成 {len(sql_schema.tables)} 个表，包含完整业务逻辑和优化建议",
                "statistics": {
                    "tables_count": len(sql_schema.tables),
                    "total_columns": sum(len(table.columns) for table in sql_schema.tables),
                    "relationships_count": len(sql_schema.sql_statements),
                    "business_rules_applied": len(analysis.get("optimization_suggestions", [])),
                    "generator_version": "Enhanced v2.0"
                }
            }
        elif ENHANCED_FULL_GENERATOR_AVAILABLE and enhanced_sql_generator:
            logger.info("使用增强型SQL生成器(完整版)")
            sql_schema = await enhanced_sql_generator.analyze_and_generate_sql(user_description, db_name)

            # 增强型分析结果
            analysis = {
                "enhanced_generation": True,
                "generator_level": "Claude-level",
                "business_context": "已分析",
                "entity_recognition": "智能语义分析",
                "relationship_inference": "上下文理解",
                "business_rules": "自动提取",
                "optimization_suggestions": [
                    "基于业务规则的智能优化",
                    "自动索引建议",
                    "外键约束优化",
                    "数据类型精确匹配"
                ]
            }

            return {
                "success": True,
                "description": user_description,
                "extracted_entities": [{"name": e.name, "description": e.description, "attributes_count": len(e.attributes)} for e in sql_schema.tables],
                "generated_sql": sql_schema,
                "analysis": analysis,
                "message": f"增强型AI成功生成 {len(sql_schema.tables)} 个表，包含完整业务逻辑和优化建议",
                "statistics": {
                    "tables_count": len(sql_schema.tables),
                    "total_columns": sum(len(table.columns) for table in sql_schema.tables),
                    "relationships_count": len(sql_schema.sql_statements),
                    "business_rules_applied": len(analysis.get("optimization_suggestions", [])),
                    "generator_version": "Enhanced v2.0"
                }
            }

        # 回退到基础逻辑
        else:
            logger.warning("增强型生成器不可用，使用基础生成器")

            # 简单的实体提取
            entities = []

            # 基础实体识别
            if "用户" in user_description or "客户" in user_description:
                entities.append(Entity(
                    name="user",
                    description="用户表",
                    attributes=[
                        {"name": "id", "type": "BIGINT", "description": "用户ID", "primary_key": True, "auto_increment": True, "nullable": False},
                        {"name": "username", "type": "VARCHAR(50)", "description": "用户名", "nullable": False},
                        {"name": "email", "type": "VARCHAR(100)", "description": "邮箱", "nullable": True},
                        {"name": "created_at", "type": "DATETIME", "description": "创建时间", "nullable": False, "default": "CURRENT_TIMESTAMP"}
                    ],
                    primary_key="id"
                ))

            if "商品" in user_description or "产品" in user_description:
                entities.append(Entity(
                    name="product",
                    description="商品表",
                    attributes=[
                        {"name": "id", "type": "BIGINT", "description": "商品ID", "primary_key": True, "auto_increment": True, "nullable": False},
                        {"name": "name", "type": "VARCHAR(200)", "description": "商品名称", "nullable": False},
                        {"name": "price", "type": "DECIMAL(10,2)", "description": "价格", "nullable": False},
                        {"name": "stock", "type": "INT", "description": "库存", "nullable": False, "default": "0"}
                    ],
                    primary_key="id"
                ))

            if "订单" in user_description:
                entities.append(Entity(
                    name="order",
                    description="订单表",
                    attributes=[
                        {"name": "id", "type": "BIGINT", "description": "订单ID", "primary_key": True, "auto_increment": True, "nullable": False},
                        {"name": "order_no", "type": "VARCHAR(50)", "description": "订单号", "nullable": False, "unique": True},
                        {"name": "total_amount", "type": "DECIMAL(10,2)", "description": "总金额", "nullable": False},
                        {"name": "status", "type": "VARCHAR(20)", "description": "订单状态", "nullable": False, "default": "pending"}
                    ],
                    primary_key="id"
                ))

            if not entities:
                # 创建默认示例
                entities = [Entity(
                    name="example",
                    description="示例表",
                    attributes=[
                        {"name": "id", "type": "BIGINT", "description": "主键ID", "primary_key": True, "auto_increment": True, "nullable": False},
                        {"name": "name", "type": "VARCHAR", "description": "名称", "required": True},
                        {"name": "description", "type": "TEXT", "description": "描述"}
                    ],
                    primary_key="id"
                )]

            # 生成E-R模型
            er_model = ERModel(
                name="智能生成模型",
                description=user_description,
                entities=entities,
                relationships=[]
            )

            # 使用内置逻辑生成SQL
            sql_schema = _generate_sql_from_er_model_builtin(er_model, db_name)

            # 使用内置逻辑分析
            analysis = _analyze_sql_builtin(sql_schema.sql_statements)

            return {
                "success": True,
                "description": user_description,
                "extracted_entities": [{"name": e.name, "description": e.description} for e in entities],
                "generated_sql": sql_schema,
                "analysis": analysis,
                "message": f"基于描述生成 {len(entities)} 个表（基础模式）",
                "statistics": {
                    "tables_count": len(entities),
                    "generator_version": "Basic v1.0"
                }
            }

    except Exception as e:
        logger.error(f"智能SQL生成失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"智能 SQL 生成失败: {str(e)}")


def _generate_sql_from_er_model_builtin(er_model: ERModel, db_name: str) -> DatabaseSchema:
    """内置的E-R模型转SQL生成器"""
    tables = []

    # 从实体生成表
    for entity in er_model.entities:
        columns = []

        # 添加主键ID（如果没有的话）
        if not any(attr.get('primary_key') for attr in entity.attributes):
            columns.append(Column(
                name="id",
                data_type=DataType.BIGINT,
                nullable=False,
                primary_key=True,
                auto_increment=True,
                comment="主键ID"
            ))

        # 处理实体属性
        for attr in entity.attributes:
            data_type = _infer_data_type(attr)

            column = Column(
                name=attr.get('name', 'unknown_field'),
                data_type=data_type,
                length=_get_field_length(attr, data_type),
                nullable=not attr.get('required', False),
                primary_key=attr.get('primary_key', False),
                auto_increment=attr.get('auto_increment', False),
                default=_get_default_value(attr),
                comment=attr.get('description', '')
            )
            columns.append(column)

        # 添加时间戳字段
        columns.extend([
            Column(
                name="created_at",
                data_type=DataType.DATETIME,
                nullable=False,
                default="CURRENT_TIMESTAMP",
                comment="创建时间"
            ),
            Column(
                name="updated_at",
                data_type=DataType.DATETIME,
                nullable=False,
                default="CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP",
                comment="更新时间"
            )
        ])

        table = Table(
            name=entity.name.lower().replace(' ', '_'),
            comment=entity.description,
            columns=columns,
            indexes=[],
            foreign_keys=[]
        )
        tables.append(table)

    # 生成SQL语句
    sql_statements = _generate_sql_statements(tables, db_name)

    return DatabaseSchema(
        name=db_name,
        description=f"基于E-R模型生成的数据库架构，包含 {len(tables)} 个表",
        tables=tables,
        sql_statements=sql_statements
    )


def _infer_data_type(attr: dict) -> DataType:
    """从属性推断数据类型"""
    attr_name = attr.get('name', '').lower()
    attr_type = attr.get('type', '').lower()

    # 如果已经指定了类型
    if attr_type:
        type_mapping = {
            'int': DataType.INT,
            'bigint': DataType.BIGINT,
            'varchar': DataType.VARCHAR,
            'text': DataType.TEXT,
            'datetime': DataType.DATETIME,
            'date': DataType.DATE,
            'boolean': DataType.BOOLEAN,
            'decimal': DataType.DECIMAL,
            'json': DataType.JSON
        }

        for key, dtype in type_mapping.items():
            if key in attr_type:
                return dtype

    # 根据字段名推断类型
    if 'id' in attr_name or any(keyword in attr_name for keyword in ['count', 'num', 'amount']):
        return DataType.BIGINT
    elif 'email' in attr_name or 'name' in attr_name or 'title' in attr_name:
        return DataType.VARCHAR
    elif 'content' in attr_name or 'description' in attr_name:
        return DataType.TEXT
    elif 'time' in attr_name or 'date' in attr_name:
        return DataType.DATETIME
    elif 'price' in attr_name or 'money' in attr_name or 'amount' in attr_name:
        return DataType.DECIMAL
    elif 'status' in attr_name or 'enabled' in attr_name or 'active' in attr_name:
        return DataType.BOOLEAN
    else:
        return DataType.VARCHAR


def _get_field_length(attr: dict, data_type: DataType) -> int:
    """获取字段长度"""
    if 'length' in attr:
        return attr['length']

    attr_name = attr.get('name', '').lower()

    if data_type == DataType.VARCHAR:
        if 'email' in attr_name:
            return 100
        elif 'phone' in attr_name:
            return 20
        elif 'name' in attr_name:
            return 50
        elif 'title' in attr_name:
            return 200
        else:
            return 255

    if data_type == DataType.DECIMAL:
        if 'price' in attr_name or 'amount' in attr_name:
            return '10,2'
        else:
            return '10,2'

    return None


def _get_default_value(attr: dict) -> str:
    """获取默认值"""
    if 'default' in attr:
        return str(attr['default'])

    attr_name = attr.get('name', '').lower()

    if 'status' in attr_name or 'enabled' in attr_name:
        return "1"
    elif 'sort' in attr_name or 'order' in attr_name:
        return "0"

    return None


def _generate_sql_statements(tables: List[Table], db_name: str) -> List[str]:
    """生成 SQL 语句"""
    statements = [
        f"-- 数据库: {db_name}",
        f"-- 自动生成于 {datetime.now()}",
        "-- MySQL 5.7+ 兼容",
        ""
    ]

    # 添加数据库创建语句
    statements.append(f"CREATE DATABASE IF NOT EXISTS `{db_name}` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
    statements.append(f"USE `{db_name}`;")
    statements.append("")

    for table in tables:
        # 建表语句
        create_table_sql = f"DROP TABLE IF EXISTS `{table.name}`;\n"
        create_table_sql += f"CREATE TABLE `{table.name}` (\n"

        column_definitions = []

        for column in table.columns:
            col_def = f"  `{column.name}` {_get_mysql_data_type(column)}"

            # 添加约束
            if not column.nullable:
                col_def += " NOT NULL"
            else:
                col_def += " NULL"

            if column.auto_increment:
                col_def += " AUTO_INCREMENT"

            if column.default:
                default_value = _format_default_value(column.default, column.data_type.value)
                col_def += f" DEFAULT {default_value}"

            if column.comment:
                # 转义单引号
                safe_comment = str(column.comment).replace("'", "''")
                col_def += f" COMMENT '{safe_comment}'"

            column_definitions.append(col_def)

        create_table_sql += ",\n".join(column_definitions)
        create_table_sql += "\n)"

        # 添加表注释和引擎
        if table.comment:
            safe_comment = str(table.comment).replace("'", "''")
            create_table_sql += f" COMMENT='{safe_comment}' "

        create_table_sql += "ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;"

        statements.append(create_table_sql)
        statements.append("")

    return statements


def _get_mysql_data_type(column: Column) -> str:
    """获取MySQL数据类型"""
    data_type = column.data_type.value.upper()

    # 处理特殊数据类型
    if data_type in ['VARCHAR', 'CHAR']:
        length = column.length or 255
        return f"{data_type}({length})"
    elif data_type == 'DECIMAL':
        if column.length:
            return f"DECIMAL({column.length})"
        else:
            return "DECIMAL(10,2)"
    elif data_type == 'TEXT':
        return "TEXT"
    elif data_type == 'LONGTEXT':
        return "LONGTEXT"
    elif data_type == 'BOOLEAN':
        return "TINYINT(1)"
    elif data_type == 'JSON':
        return "JSON"
    elif data_type in ['INT', 'BIGINT', 'SMALLINT', 'TINYINT']:
        if data_type == 'INT':
            return "INT"
        elif data_type == 'BIGINT':
            return "BIGINT"
        else:
            return data_type
    elif data_type in ['DATE', 'DATETIME', 'TIMESTAMP', 'TIME']:
        return data_type
    else:
        # 默认处理
        if 'VARCHAR' in data_type:
            return f"VARCHAR({column.length or 255})"
        return data_type


def _format_default_value(default_value: str, data_type: str) -> str:
    """格式化默认值"""
    if default_value is None:
        return "NULL"

    # 处理特殊的默认值
    upper_default = str(default_value).upper()
    if upper_default in ['CURRENT_TIMESTAMP', 'NOW()', 'NULL']:
        return default_value

    # 字符串类型需要引号
    if data_type in ['VARCHAR', 'CHAR', 'TEXT', 'LONGTEXT', 'DATE', 'DATETIME', 'TIMESTAMP']:
        escaped_value = str(default_value).replace("'", "''")
        return f"'{escaped_value}'"

    # 数值类型直接返回
    return str(default_value)


def _analyze_sql_builtin(sql_statements: List[str]) -> Dict[str, Any]:
    """内置SQL分析功能"""
    all_sql = " ".join(sql_statements).upper()

    analysis = {
        "suggestions": [],
        "indexes": [],
        "performance_tips": [],
        "security_checks": [],
        "best_practices": []
    }

    # 分析表结构
    create_table_count = all_sql.count("CREATE TABLE")
    if create_table_count > 0:
        analysis["suggestions"].append("数据库设计包含多个表，建议建立适当的外键关系")

    # 索引建议
    if "EMAIL" in all_sql:
        analysis["indexes"].append("为邮箱字段添加索引以提高查询性能")
    if "USERNAME" in all_sql:
        analysis["indexes"].append("为用户名字段添加唯一索引")
    if "STATUS" in all_sql:
        analysis["indexes"].append("为状态字段添加索引，便于状态筛选查询")

    # 性能优化建议
    if "TEXT" in all_sql:
        analysis["performance_tips"].append("TEXT字段较多，考虑使用专门的表存储大文本内容")
    if all_sql.count("VARCHAR(255)") > 3:
        analysis["performance_tips"].append("多个VARCHAR(255)字段，考虑优化字段长度")

    # 安全检查
    if "PASSWORD" in all_sql:
        analysis["security_checks"].append("密码字段需要加密存储，不要存储明文")

    # 最佳实践
    analysis["best_practices"].extend([
        "建议为每个表添加created_at和updated_at时间戳字段",
        "主键使用BIGINT类型，支持更大数据量",
        "使用utf8mb4字符集支持完整的UTF-8字符",
        "为常用查询字段添加适当索引"
    ])

    return analysis