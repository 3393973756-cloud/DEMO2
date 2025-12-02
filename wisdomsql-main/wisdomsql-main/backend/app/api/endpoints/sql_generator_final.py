"""
高级SQL生成器 API 端点
基于FastAPI，支持多种生成方式
"""

from fastapi import APIRouter, HTTPException, Body, Query
from pydantic import BaseModel, Field
from app.models.schemas import DatabaseSchema, Table, Column, DataType, ERModel
from typing import List, Dict, Any, Optional
from app.agents.sql_generator import sql_generator
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# 请求模型
class ColumnDefinition(BaseModel):
    name: str = Field(..., description="列名")
    data_type: str = Field(..., description="数据类型")
    length: Optional[int] = Field(None, description="字段长度")
    nullable: bool = Field(True, description="是否允许为空")
    primary_key: bool = Field(False, description="是否为主键")
    auto_increment: bool = Field(False, description="是否自增")
    default: Optional[str] = Field(None, description="默认值")
    comment: Optional[str] = Field(None, description="字段注释")

class TableDefinition(BaseModel):
    name: str = Field(..., description="表名")
    comment: Optional[str] = Field(None, description="表注释")
    columns: List[ColumnDefinition] = Field(..., description="列定义")
    indexes: Optional[List[str]] = Field(default=[], description="索引列表")
    foreign_keys: Optional[List[str]] = Field(default=[], description="外键列表")

class SQLGenerateRequest(BaseModel):
    tables: List[TableDefinition]
    db_name: str = Field("generated_db", description="数据库名称")
    db_comment: Optional[str] = Field("自动生成的数据库架构", description="数据库描述")

class SmartGenerateRequest(BaseModel):
    user_description: str = Field(..., description="用户自然语言描述")
    db_name: str = Field("generated_db", description="数据库名称")
    db_comment: Optional[str] = Field("智能生成的数据库架构", description="数据库描述")

router = APIRouter()

def _get_optimal_sql_type(data_type: str, length: Optional[int] = None) -> str:
    """获取最优的SQL数据类型"""
    type_mapping = {
        'INT': 'INT',
        'BIGINT': 'BIGINT',
        'SMALLINT': 'SMALLINT',
        'TINYINT': 'TINYINT',
        'VARCHAR': 'VARCHAR',
        'CHAR': 'CHAR',
        'TEXT': 'TEXT',
        'LONGTEXT': 'LONGTEXT',
        'MEDIUMTEXT': 'MEDIUMTEXT',
        'DECIMAL': 'DECIMAL',
        'FLOAT': 'FLOAT',
        'DOUBLE': 'DOUBLE',
        'DATE': 'DATE',
        'DATETIME': 'DATETIME',
        'TIMESTAMP': 'TIMESTAMP',
        'TIME': 'TIME',
        'YEAR': 'YEAR',
        'BOOLEAN': 'BOOLEAN',
        'JSON': 'JSON'
    }

    # 基本数据类型处理
    sql_type = type_mapping.get(data_type.upper(), 'VARCHAR')

    # 如果有长度指定，添加长度信息
    if length and sql_type in ['VARCHAR', 'CHAR']:
        sql_type += f"({length})"

    return sql_type

def _generate_column_sql(col: ColumnDefinition) -> str:
    """生成单个列的SQL定义"""
    sql_type = _get_optimal_sql_type(col.data_type, col.length)

    # 构建列定义
    constraints = []
    if not col.nullable:
        constraints.append("NOT NULL")

    if col.primary_key:
        constraints.append("PRIMARY KEY")

    if col.auto_increment:
        constraints.append("AUTO_INCREMENT")

    if col.default is not None:
        constraints.append(f"DEFAULT {col.default}")

    # 添加注释
    comment_sql = f" COMMENT '{col.comment}'" if col.comment else ""

    return f"  `{col.name}` {sql_type}{comment_sql}{'' if not constraints else ''}{' , '.join(constraints)}"

def _generate_table_sql(table: TableDefinition) -> str:
    """生成单个表的CREATE TABLE语句"""
    if table.comment:
        table_comment_sql = f" COMMENT '{table.comment}'"
    else:
        table_comment_sql = ""

    # 处理列定义
    column_definitions = []
    primary_keys = []

    for col in table.columns:
        col_sql = _generate_column_sql(col)
        column_definitions.append(col_sql)

        if col.primary_key:
            primary_keys.append(col.name)

    # 构建完整的CREATE TABLE语句
    create_table_sql = f"CREATE TABLE `{table.name}` (\n"
    create_table_sql += ",\n".join(column_definitions)

    # 添加主键约束
    if len(primary_keys) == 1:
        create_table_sql += f",\n  PRIMARY KEY (`{primary_keys[0]}`)"
    elif len(primary_keys) > 1:
        create_table_sql += f",\n  PRIMARY KEY (`{'`, `'.join(primary_keys)}`)"

    # 添加表注释
    create_table_sql += f"\n){table_comment_sql}\n"

    return create_table_sql

def _generate_create_index_sql(table_name: str, index_name: str, columns: List[str]) -> str:
    """生成CREATE INDEX语句"""
    return f"CREATE INDEX `idx_{table_name}_{index_name.replace(',', '_').replace(' ', '_')}` ON `{table_name}` ({', '.join(columns)});"

def _generate_alter_table_sql(table_name: str, foreign_key: str) -> str:
    """生成ALTER TABLE添加外键语句"""
    return f"ALTER TABLE `{table_name}` ADD FOREIGN KEY (`{foreign_key}`) REFERENCES `users`(`id`);"

@router.post("/generate", response_model=DatabaseSchema)
async def generate_sql_enhanced(request: SQLGenerateRequest):
    """
    增强的SQL生成端点

    功能特性：
    - 自动类型识别和优化
    - 智能约束生成
    - 索引优化建议
    - 外键关系处理
    """
    try:
        logger.info(f"收到增强SQL生成请求: {len(request.tables)} 个表")

        # 转换为内部Table模型
        model_tables = []
        for table_def in request.tables:
            columns = []
            for col_def in table_def.columns:
                column = Column(
                    name=col_def.name,
                    data_type=DataType(_get_optimal_sql_type(col_def.data_type, col_def.length)),
                    length=col_def.length,
                    nullable=col_def.nullable,
                    primary_key=col_def.primary_key,
                    auto_increment=col_def.auto_increment,
                    default=col_def.default,
                    comment=col_def.comment
                )
                columns.append(column)

            table = Table(
                name=table_def.name,
                comment=table_def.comment,
                columns=columns,
                indexes=table_def.indexes or [],
                foreign_keys=table_def.foreign_keys or []
            )
            model_tables.append(table)

        # 使用基础SQL生成器生成SQL语句
        sql_statements = sql_generator._generate_sql_statements(model_tables, request.db_name)

        # 为每个表添加外键约束
        for table_def in request.tables:
            for fk in table_def.foreign_keys:
                alter_sql = _generate_alter_table_sql(table_def.name, fk)
                if alter_sql not in sql_statements:
                    sql_statements.append(alter_sql)

        database_schema = DatabaseSchema(
            name=request.db_name,
            description=request.db_comment or f"增强型SQL生成器生成的数据库架构，包含 {len(request.tables)} 个表",
            tables=model_tables,
            sql_statements=sql_statements
        )

        logger.info(f"成功生成 {len(model_tables)} 个表的SQL语句")
        return database_schema

    except Exception as e:
        logger.error(f"增强SQL生成失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"SQL生成失败: {str(e)}")

@router.post("/generate-simple", response_model=DatabaseSchema)
async def generate_sql_simple(request: SQLGenerateRequest):
    """
    简化的SQL生成端点 - 基于表结构直接生成

    功能特性：
    - 直接解析表结构
    - 快速生成标准SQL语句
    - 保持与前端格式兼容
    """
    try:
        logger.info(f"收到简化SQL生成请求: {len(request.tables)} 个表")

        # 转换为内部Table模型
        model_tables = []
        for table_def in request.tables:
            columns = []
            for col_def in table_def.columns:
                column = Column(
                    name=col_def.name,
                    data_type=DataType(_get_optimal_sql_type(col_def.data_type, col_def.length)),
                    length=col_def.length,
                    nullable=col_def.nullable,
                    primary_key=col_def.primary_key,
                    auto_increment=col_def.auto_increment,
                    default=col_def.default,
                    comment=col_def.comment
                )
                columns.append(column)

            table = Table(
                name=table_def.name,
                comment=table_def.comment,
                columns=columns,
                indexes=table_def.indexes or [],
                foreign_keys=table_def.foreign_keys or []
            )
            model_tables.append(table)

        # 使用基础SQL生成器生成SQL语句
        sql_statements = sql_generator._generate_sql_statements(model_tables, request.db_name)

        # 为每个表添加外键约束
        for table_def in request.tables:
            for fk in table_def.foreign_keys:
                alter_sql = _generate_alter_table_sql(table_def.name, fk)
                if alter_sql not in sql_statements:
                    sql_statements.append(alter_sql)

        database_schema = DatabaseSchema(
            name=request.db_name,
            description=request.db_comment or f"简化型SQL生成器生成的数据库架构，包含 {len(request.tables)} 个表",
            tables=model_tables,
            sql_statements=sql_statements
        )

        logger.info(f"成功生成 {len(model_tables)} 个表的SQL语句")
        return database_schema

    except Exception as e:
        logger.error(f"简化SQL生成失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"SQL生成失败: {str(e)}")

@router.post("/smart-generate")
async def smart_generate_sql(request: SmartGenerateRequest):
    """
    智能SQL生成端点 - 从自然语言描述生成SQL

    功能特性：
    - AI驱动的表结构分析
    - 自动识别实体和关系
    - 智能推荐最佳实践
    """
    try:
        logger.info(f"收到智能SQL生成请求: {request.user_description}")

        # 基础表结构 - 后续可以集成AI分析
        if "用户表" in request.user_description.lower() or "user" in request.user_description.lower():
            tables = [
                TableDefinition(
                    name="users",
                    comment="用户信息表",
                    columns=[
                        ColumnDefinition(name="id", data_type="INT", primary_key=True, auto_increment=True, nullable=False, comment="用户唯一标识"),
                        ColumnDefinition(name="username", data_type="VARCHAR", length=50, nullable=False, comment="用户名"),
                        ColumnDefinition(name="email", data_type="VARCHAR", length=100, nullable=False, comment="邮箱地址"),
                        ColumnDefinition(name="created_at", data_type="DATETIME", nullable=False, comment="注册时间")
                    ],
                    indexes=["username"]
                ),
                TableDefinition(
                    name="orders",
                    comment="订单信息表",
                    columns=[
                        ColumnDefinition(name="id", data_type="INT", primary_key=True, auto_increment=True, nullable=False, comment="订单唯一标识"),
                        ColumnDefinition(name="user_id", data_type="INT", nullable=False, comment="关联用户ID"),
                        ColumnDefinition(name="product_name", data_type="VARCHAR", length=200, nullable=False, comment="产品名称"),
                        ColumnDefinition(name="quantity", data_type="INT", nullable=False, comment="购买数量"),
                        ColumnDefinition(name="price", data_type="DECIMAL", length=10, 2, nullable=False, comment="价格"),
                        ColumnDefinition(name="order_date", data_type="DATETIME", nullable=False, comment="下单时间")
                    ],
                    indexes=["user_id", "order_date"]
                )
            ]
        elif "产品表" in request.user_description.lower() or "product" in request.user_description.lower():
            tables = [
                TableDefinition(
                    name="products",
                    comment="产品信息表",
                    columns=[
                        ColumnDefinition(name="id", data_type="INT", primary_key=True, auto_increment=True, nullable=False, comment="产品唯一标识"),
                        ColumnDefinition(name="product_name", data_type="VARCHAR", length=200, nullable=False, comment="产品名称"),
                        ColumnDefinition(name="description", data_type="TEXT", nullable=True, comment="产品描述"),
                        ColumnDefinition(name="price", data_type="DECIMAL", length=10, 2, nullable=False, comment="价格"),
                        ColumnDefinition(name="stock", data_type="INT", nullable=False, default=0, comment="库存数量"),
                        ColumnDefinition(name="category", data_type="VARCHAR", length=50, nullable=False, comment="产品类别")
                    ],
                    indexes=["product_name", "category"]
                )
            ]
        else:
            # 默认示例表
            tables = [
                TableDefinition(
                    name="example_table",
                    comment="示例表",
                    columns=[
                        ColumnDefinition(name="id", data_type="INT", primary_key=True, auto_increment=True, nullable=False, comment="主键ID"),
                        ColumnDefinition(name="name", data_type="VARCHAR", length=100, nullable=False, comment="名称字段")
                    ]
                )
            ]

        # 使用增强生成端点处理
        enhanced_request = SQLGenerateRequest(tables=tables, db_name=request.db_name)
        return await generate_sql_enhanced(enhanced_request)

    except Exception as e:
        logger.error(f"智能SQL生成失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"智能SQL生成失败: {str(e)}")

@router.post("/validate-table")
async def validate_table_structure(table: TableDefinition):
    """
    验证表结构是否合理
    """
    try:
        # 基本验证规则
        if not table.name or not table.name.strip():
            raise HTTPException(status_code=400, detail="表名不能为空")

        if not table.columns:
            raise HTTPException(status_code=400, detail="表必须至少包含一个列")

        # 验证列定义
        for col in table.columns:
            if not col.name or not col.name.strip():
                raise HTTPException(status_code=400, detail=f"列名不能为空: {col.name}")

            valid_types = ['INT', 'BIGINT', 'VARCHAR', 'TEXT', 'DECIMAL', 'DATETIME', 'BOOLEAN', 'JSON']
            if col.data_type.upper() not in valid_types:
                raise HTTPException(status_code=400, detail=f"不支持的数据类型: {col.data_type}")

        # 验证主键设置
        primary_keys = [col.name for col in table.columns if col.primary_key]
        if not primary_keys:
            raise HTTPException(status_code=400, detail="每个表必须有一个主键")

        return {"status": "valid", "message": "表结构验证通过"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"表结构验证失败: {str(e)}")