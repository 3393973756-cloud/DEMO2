"""
SQL 生成器 API 端点 - 修复版
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.models.schemas import DatabaseSchema, Table, Column, DataType, ERModel
from typing import List, Dict, Any
from app.agents.sql_generator import sql_generator
from datetime import datetime

router = APIRouter()

class SQLGenerateRequest(BaseModel):
    tables: list
    db_name: str = "generated_db"

@router.post("/generate", response_model=DatabaseSchema)
async def generate_sql(request: SQLGenerateRequest):
    """
    生成 SQL 建表语句

    Args:
        request: SQL生成请求对象

    Returns:
        DatabaseSchema: 数据库架构
    """
    try:
        tables = request.tables
        db_name = request.db_name

        # 转换为模型对象
        model_tables = []
        for table_data in tables:
            columns = []
            for col_data in table_data.get("columns", []):
                column = Column(
                    name=col_data["name"],
                    data_type=DataType(col_data["data_type"]),
                    length=col_data.get("length"),
                    nullable=col_data.get("nullable", True),
                    primary_key=col_data.get("primary_key", False),
                    auto_increment=col_data.get("auto_increment", False),
                    default=col_data.get("default"),
                    comment=col_data.get("comment")
                )
                columns.append(column)

            table = Table(
                name=table_data["name"],
                comment=table_data.get("comment"),
                columns=columns,
                indexes=table_data.get("indexes", []),
                foreign_keys=table_data.get("foreign_keys", [])
            )
            model_tables.append(table)

        # 生成 SQL 语句
        sql_statements = _generate_sql_statements(model_tables, db_name)

        database_schema = DatabaseSchema(
            name=db_name,
            description=f"自动生成的数据库架构，包含 {len(tables)} 个表",
            tables=model_tables,
            sql_statements=sql_statements
        )

        return database_schema

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"SQL 生成失败: {str(e)}")


@router.post("/generate-from-er", response_model=DatabaseSchema)
async def generate_sql_from_er_model(er_model: ERModel, db_name: str = "generated_db"):
    """
    从 E-R 模型生成 SQL 建表语句

    Args:
        er_model: E-R 模型
        db_name: 数据库名称

    Returns:
        DatabaseSchema: 数据库架构
    """
    try:
        # 使用智能 SQL 生成器
        database_schema = sql_generator.generate_sql_from_er_model(er_model, db_name)
        return database_schema

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"从 E-R 模型生成 SQL 失败: {str(e)}")


def _generate_sql_statements(tables: List[Table], db_name: str) -> List[str]:
    """生成 SQL 语句"""
    statements = [f"-- 数据库: {db_name}\n-- 自动生成于 {datetime.now()}", ""]

    for table in tables:
        # 建表语句
        create_table_sql = f"CREATE TABLE `{table.name}` (\n"

        column_definitions = []
        primary_keys = []

        for column in table.columns:
            col_def = f"  `{column.name}` {column.data_type}"

            # 添加长度信息
            if column.length:
                col_def += f"({column.length})"

            # 添加约束
            constraints = []
            if not column.nullable:
                constraints.append("NOT NULL")
            if column.primary_key:
                constraints.append("PRIMARY KEY")
                primary_keys.append(column.name)
            if column.auto_increment:
                constraints.append("AUTO_INCREMENT")
            if column.default:
                constraints.append(f"DEFAULT {column.default}")

            if constraints:
                col_def += " " + " ".join(constraints)

            # 添加注释
            if column.comment:
                col_def += f" COMMENT '{column.comment}'"

            column_definitions.append(col_def)

        # 添加列定义
        create_table_sql += ",\n".join(column_definitions)

        # 添加主键约束（如果有多个主键）
        if len(primary_keys) > 1:
            create_table_sql += f",\n  PRIMARY KEY (`{'`, `'.join(primary_keys)}`)"

        create_table_sql += "\n)"

        # 添加表注释
        if table.comment:
            create_table_sql += f" COMMENT='{table.comment}'"

        create_table_sql += ";"
        statements.append(create_table_sql)

        # 添加索引
        for index in table.indexes:
            if isinstance(index, str):
                statements.append(f"CREATE INDEX `{index}_idx` ON `{table.name}` (`{index}`);")
            elif isinstance(index, dict):
                index_name = index.get("name", f"idx_{table.name}")
                index_columns = index.get("columns", [])
                statements.append(f"CREATE INDEX `{index_name}` ON `{table.name}` (`{'`, `'.join(index_columns)}`);")

        # 添加外键约束
        for fk in table.foreign_keys:
            if isinstance(fk, str):
                # 简单字符串格式，需要解析
                parts = fk.split('.')
                if len(parts) >= 2:
                    ref_table = parts[0]
                    ref_column = parts[1] if len(parts) > 1 else 'id'
                    statements.append(f"ALTER TABLE `{table.name}` ADD FOREIGN KEY (`{fk}`) REFERENCES `{ref_table}` (`{ref_column}`);")
            elif isinstance(fk, dict):
                # 详细外键定义
                fk_name = fk.get("name", f"fk_{table.name}_{fk.get('column', 'id')}")
                fk_column = fk.get("column")
                ref_table = fk.get("references_table")
                ref_column = fk.get("references_column", "id")
                statements.append(f"ALTER TABLE `{table.name}` ADD CONSTRAINT `{fk_name}` FOREIGN KEY (`{fk_column}`) REFERENCES `{ref_table}` (`{ref_column}`);")

    statements.append("")
    return statements