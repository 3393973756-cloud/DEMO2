"""
增强型SQL生成器 API 端点
基于智能理解和表结构的高质量SQL语句生成
"""

from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel
from app.models.schemas import DatabaseSchema, Table, Column, DataType, ERModel
from typing import List, Dict, Any, Optional
from app.agents.sql_generator import sql_generator
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# 请求模型
class TableRequest(BaseModel):
    name: str
    comment: Optional[str] = None
    columns: List[Dict[str, Any]]
    indexes: Optional[List[str]] = []
    foreign_keys: Optional[List[str]] = []

class SQLGenerateRequest(BaseModel):
    tables: List[TableRequest]
    db_name: str = "generated_db"

router = APIRouter()

def _get_sql_type_mapping():
    """获取SQL数据类型映射"""
    return {
        'INT': 'INT',
        'BIGINT': 'BIGINT',
        'VARCHAR': 'VARCHAR',
        'TEXT': 'TEXT',
        'DECIMAL': 'DECIMAL',
        'DATE': 'DATE',
        'DATETIME': 'DATETIME',
        'BOOLEAN': 'BOOLEAN',
        'JSON': 'JSON'
    }

def _generate_create_table_sql(table: TableRequest, db_name: str) -> str:
    """生成单个表的CREATE TABLE语句"""
    type_mapping = _get_sql_type_mapping()

    # 表名和注释
    table_comment_sql = f" COMMENT '{table.comment}'" if table.comment else ""

    # 列定义
    column_defs = []
    primary_keys = []

    for col in table.columns:
        col_name = col['name']
        col_type = col.get('data_type', 'VARCHAR').upper()

        # 确保数据类型有效
        if col_type not in type_mapping:
            col_type = 'VARCHAR'

        # 构建列定义
        col_def = f"  `{col_name}` {type_mapping[col_type]}"

        # 添加长度信息
        if col.get('length'):
            col_def += f"({col['length']})"

        # 添加约束
        constraints = []

        if not col.get('nullable', True):
            constraints.append("NOT NULL")

        if col.get('primary_key', False):
            constraints.append("PRIMARY KEY")
            primary_keys.append(col_name)

        if col.get('auto_increment', False):
            constraints.append("AUTO_INCREMENT")

        if col.get('default'):
            constraints.append(f"DEFAULT {col['default']}")

        if constraints:
            col_def += " " + " ".join(constraints)

        # 添加注释
        if col.get('comment'):
            col_def += f" COMMENT '{col['comment']}'"

        column_defs.append(col_def)

    # 添加主键约束
    if len(primary_keys) == 1:
        column_defs.append(f"  PRIMARY KEY (`{'`, `'.join(primary_keys)}`)")
    elif len(primary_keys) > 1:
        column_defs.append(f"  PRIMARY KEY (`{'`, `'.join(primary_keys)}`)")

    # 构建完整的CREATE TABLE语句
    create_sql = f"CREATE TABLE `{table.name}` (\n"
    create_sql += ",\n".join(column_defs)
    create_sql += f"\n){table_comment_sql}\n"

    return create_sql

def _generate_constraints_sql(table: TableRequest) -> List[str]:
    """生成约束语句"""
    constraints_sql = []

    # 处理索引
    for index in table.indexes:
        if isinstance(index, str):
            # 简单索引
            index_name = f"idx_{table.name}_{index.replace(',', '_').replace(' ', '_')}"
            constraints_sql.append(f"CREATE INDEX `{index_name}` ON `{table.name}` (`{index}`);")
        elif isinstance(index, dict):
            # 复合索引
            index_name = index.get('name', f"idx_{table.name}")
            index_columns = index.get('columns', [])
            constraints_sql.append(f"CREATE INDEX `{index_name}` ON `{table.name}` (`{'`, `'.join(index_columns)}`);")

    # 处理外键
    for fk in table.foreign_keys:
        if isinstance(fk, str):
            # 简单外键定义: table.column
            parts = fk.split('.')
            if len(parts) >= 2:
                ref_table = parts[0]
                ref_column = parts[1] if len(parts) > 1 else 'id'
                constraints_sql.append(f"ALTER TABLE `{table.name}` ADD FOREIGN KEY (`{fk}`) REFERENCES `{ref_table}` (`{ref_column}`);")
        elif isinstance(fk, dict):
            # 详细外键定义
            fk_name = fk.get('name', f"fk_{table.name}_{fk.get('column', 'id')}")
            fk_column = fk.get('column')
            ref_table = fk.get('references_table')
            ref_column = fk.get('references_column', 'id')
            on_delete = fk.get('on_delete', 'CASCADE')
            on_update = fk.get('on_update', 'CASCADE')

            constraints_sql.append(f"ALTER TABLE `{table.name}` ADD CONSTRAINT `{fk_name}` FOREIGN KEY (`{fk_column}`) REFERENCES `{ref_table}` (`{ref_column}`) ON DELETE {on_delete} ON UPDATE {on_update};")

    return constraints_sql

@router.post("/generate-enhanced", response_model=DatabaseSchema)
async def generate_sql_enhanced(request: SQLGenerateRequest):
    """
    增强型SQL生成端点

    基于表结构生成高质量的SQL语句，包括：
    - 自动识别数据类型
    - 智能约束处理
    - 完整的索引和外键管理
    - 详细的注释和文档
    """
    try:
        logger.info(f"收到SQL生成请求: {len(request.tables)} 个表")

        # 转换为内部数据模型
        model_tables = []
        for table_data in request.tables:
            columns = []
            for col_data in table_data.columns:
                column = Column(
                    name=col_data["name"],
                    data_type=DataType(col_data.get("data_type", "VARCHAR")),
                    length=col_data.get("length"),
                    nullable=col_data.get("nullable", True),
                    primary_key=col_data.get("primary_key", False),
                    auto_increment=col_data.get("auto_increment", False),
                    default=col_data.get("default"),
                    comment=col_data.get("comment")
                )
                columns.append(column)

            table = Table(
                name=table_data.name,
                comment=table_data.comment,
                columns=columns,
                indexes=table_data.indexes or [],
                foreign_keys=table_data.foreign_keys or []
            )
            model_tables.append(table)

        # 使用基础SQL生成器生成语句
        sql_statements = []

        # 添加数据库头部
        sql_statements.append(f"-- 数据库: {request.db_name}")
        sql_statements.append(f"-- 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        sql_statements.append(f"-- 生成方式: WisdomSQL 增强型SQL生成器")
        sql_statements.append("")

        # 为每个表生成CREATE TABLE语句
        for table_data in request.tables:
            create_sql = _generate_create_table_sql(table_data, request.db_name)
            sql_statements.append(create_sql)
            sql_statements.append("")

        # 生成约束语句
        for table_data in request.tables:
            constraints_sql = _generate_constraints_sql(table_data)
            sql_statements.extend(constraints_sql)

        # 创建数据库架构对象
        database_schema = DatabaseSchema(
            name=request.db_name,
            description=f"增强型SQL生成器生成的数据库架构，包含 {len(request.tables)} 个表",
            tables=model_tables,
            sql_statements=sql_statements
        )

        logger.info(f"成功生成 {len(request.tables)} 个表的SQL语句")
        return database_schema

    except Exception as e:
        logger.error(f"SQL生成失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"SQL生成失败: {str(e)}")

@router.post("/generate", response_model=DatabaseSchema)
async def generate_sql_original(tables: list, db_name: str = "generated_db"):
    """
    原始SQL生成端点（保持向后兼容）
    """
    try:
        # 转换为TableRequest格式
        table_requests = []
        for table in tables:
            table_request = TableRequest(
                name=table.get("name", ""),
                comment=table.get("comment"),
                columns=table.get("columns", []),
                indexes=table.get("indexes", []),
                foreign_keys=table.get("foreign_keys", [])
            )
            table_requests.append(table_request)

        # 调用增强型生成器
        result = await generate_sql_enhanced(SQLGenerateRequest(tables=table_requests, db_name=db_name))
        return result

    except Exception as e:
        logger.error(f"原始SQL生成失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"SQL生成失败: {str(e)}")

# 兼容性端点：智能生成
@router.post("/smart-generate")
async def smart_generate_sql(request: Dict[str, Any] = Body(...)):
    """
    智能SQL生成 - 从自然语言描述生成表结构
    """
    try:
        user_description = request.get("user_description", "")
        db_name = request.get("db_name", "generated_db")

        if not user_description:
            raise HTTPException(status_code=400, detail="用户描述不能为空")

        # 这里可以集成AI分析，但为简化起见，暂时返回基本表结构
        # TODO: 集成AI分析表结构

        # 示例：根据描述创建基本用户表
        tables = []

        if "用户" in user_description.lower() or "user" in user_description.lower():
            tables.append(TableRequest(
                name="users",
                comment="用户信息表",
                columns=[
                    {"name": "id", "data_type": "INT", "primary_key": True, "auto_increment": True, "nullable": False, "comment": "用户唯一标识"},
                    {"name": "username", "data_type": "VARCHAR", "length": 50, "nullable": False, "comment": "用户名"},
                    {"name": "email", "data_type": "VARCHAR", "length": 100, "nullable": False, "comment": "邮箱地址"},
                    {"name": "created_at", "data_type": "DATETIME", "nullable": False, "comment": "创建时间"}
                ],
                indexes=["username"],
                foreign_keys=[]
            ))

        if "订单" in user_description.lower() or "order" in user_description.lower():
            tables.append(TableRequest(
                name="orders",
                comment="订单信息表",
                columns=[
                    {"name": "id", "data_type": "INT", "primary_key": True, "auto_increment": True, "nullable": False, "comment": "订单唯一标识"},
                    {"name": "user_id", "data_type": "INT", "nullable": False, "comment": "用户ID"},
                    {"name": "product_name", "data_type": "VARCHAR", "length": 200, "nullable": False, "comment": "产品名称"},
                    {"name": "quantity", "data_type": "INT", "nullable": False, "comment": "数量"},
                    {"name": "price", "data_type": "DECIMAL", "length": "10,2", "nullable": False, "comment": "价格"},
                    {"name": "order_date", "data_type": "DATETIME", "nullable": False, "comment": "下单时间"}
                ],
                indexes=["user_id", "order_date"],
                foreign_keys=["user_id"]
            ))

        # 调用增强型生成器
        result = await generate_sql_enhanced(SQLGenerateRequest(tables=tables, db_name=db_name))

        logger.info(f"智能生成完成，创建了 {len(tables)} 个表")
        return result

    except Exception as e:
        logger.error(f"智能SQL生成失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"智能SQL生成失败: {str(e)}")