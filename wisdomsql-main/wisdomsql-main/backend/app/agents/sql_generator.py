"""
SQL 生成智能体

负责：
1. 根据实体关系模型生成 SQL 建表语句
2. 自动识别数据类型
3. 生成索引和外键约束
4. 优化 SQL 语句
"""

import re
from typing import List, Dict, Any, Optional
from app.models.schemas import (
    DatabaseSchema, Table, Column, DataType,
    Entity, Relationship, ERModel
)
import logging

logger = logging.getLogger(__name__)


class SQLGenerator:
    """SQL 生成器"""

    def __init__(self):
        # 数据类型映射
        self.data_type_mapping = {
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

        # 列类型到数据库类型的详细映射
        self.type_detailed_mapping = {
            # 整数类型
            'INT': {
                'INT': 'INT',
                'BIGINT': 'BIGINT',
                'SMALLINT': 'SMALLINT',
                'TINYINT': 'TINYINT'
            },
            # 字符串类型
            'VARCHAR': {
                'VARCHAR': 'VARCHAR',
                'CHAR': 'CHAR',
                'TEXT': 'TEXT',
                'LONGTEXT': 'LONGTEXT',
                'MEDIUMTEXT': 'MEDIUMTEXT'
            },
            # 浮点数类型
            'DECIMAL': {
                'DECIMAL': 'DECIMAL',
                'FLOAT': 'FLOAT',
                'DOUBLE': 'DOUBLE'
            },
            # 日期时间类型
            'DATETIME': {
                'DATETIME': 'DATETIME',
                'TIMESTAMP': 'TIMESTAMP',
                'DATE': 'DATE',
                'TIME': 'TIME',
                'YEAR': 'YEAR'
            },
            # 布尔类型
            'BOOLEAN': {
                'BOOLEAN': 'BOOLEAN',
                'TINYINT(1)': 'TINYINT(1)'
            }
        }

    def generate_sql_from_er_model(self, er_model: ERModel, db_name: str = "generated_db") -> DatabaseSchema:
        """
        从 E-R 模型生成 SQL 建表语句

        Args:
            er_model: E-R 模型
            db_name: 数据库名称

        Returns:
            DatabaseSchema: 数据库架构
        """
        try:
            logger.info(f"开始从 E-R 模型生成 SQL，数据库: {db_name}")

            # 1. 转换实体为表结构
            tables = self._entities_to_tables(er_model.entities)

            # 2. 处理关系，添加外键约束
            self._add_foreign_keys(tables, er_model.relationships)

            # 3. 生成 SQL 语句
            sql_statements = self._generate_sql_statements(tables, db_name)

            # 4. 生成数据库架构
            database_schema = DatabaseSchema(
                name=db_name,
                description=f"基于 E-R 模型生成的数据库，包含 {len(tables)} 个表",
                tables=tables,
                sql_statements=sql_statements
            )

            logger.info(f"SQL 生成完成，共生成 {len(tables)} 个表，{len(sql_statements)} 条语句")

            return database_schema

        except Exception as e:
            logger.error(f"SQL 生成失败: {str(e)}")
            raise

    def _entities_to_tables(self, entities: List[Entity]) -> List[Table]:
        """将实体转换为表结构"""
        tables = []

        for entity in entities:
            table = Table(
                name=entity.name.lower(),
                comment=entity.description or f"{entity.name}表",
                columns=self._entity_to_columns(entity),
                indexes=[],
                foreign_keys=[]
            )
            tables.append(table)

        return tables

    def _entity_to_columns(self, entity: Entity) -> List[Column]:
        """将实体属性转换为表列"""
        columns = []

        # 首先添加基础列
        columns.extend([
            Column(
                name="id",
                data_type=DataType.BIGINT,
                length=None,
                nullable=False,
                primary_key=True,
                auto_increment=True,
                default=None,
                comment=f"{entity.name}主键ID"
            ),
            Column(
                name="created_at",
                data_type=DataType.DATETIME,
                length=None,
                nullable=False,
                primary_key=False,
                auto_increment=False,
                default="CURRENT_TIMESTAMP",
                comment="创建时间"
            ),
            Column(
                name="updated_at",
                data_type=DataType.DATETIME,
                length=None,
                nullable=False,
                primary_key=False,
                auto_increment=False,
                default="CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP",
                comment="更新时间"
            )
        ])

        # 处理实体属性
        for attr in entity.attributes:
            if attr['name'] in ['id', 'created_at', 'updated_at']:
                continue  # 跳过已添加的基础列

            # 推断数据类型
            inferred_type = self._infer_column_type(attr['name'], attr['type'], attr.get('description', ''))

            column = Column(
                name=attr['name'],
                data_type=DataType(inferred_type),
                length=self._get_column_length(inferred_type),
                nullable=not attr.get('required', False),
                primary_key=attr.get('primary_key', False),
                auto_increment=attr.get('auto_increment', False),
                default=attr.get('default'),
                comment=attr.get('description', f"{attr['name']}字段")
            )
            columns.append(column)

        return columns

    def _infer_column_type(self, column_name: str, column_type: str, description: str = "") -> str:
        """推断列数据类型"""
        column_name_lower = column_name.lower()
        description_lower = description.lower() if description else ""

        # 优先使用已指定的类型
        if column_type and column_type != 'string':
            # 检查是否是有效的数据类型
            valid_types = list(self.data_type_mapping.values())
            if any(column_type.upper() == vt for vt in valid_types):
                return column_type.upper()

        # 根据字段名推断类型
        if any(keyword in column_name_lower for keyword in ['id', 'key', '标识']):
            return 'BIGINT'

        if any(keyword in column_name_lower for keyword in ['password', 'pass', '密']):
            return 'VARCHAR'

        if any(keyword in column_name_lower for keyword in ['email', 'mail', '邮箱', '邮件']):
            return 'VARCHAR'

        if any(keyword in column_name_lower for keyword in ['phone', 'mobile', 'tel', '电话']):
            return 'VARCHAR'

        if any(keyword in column_name_lower for keyword in ['url', 'link', '链接', '地址']):
            return 'VARCHAR'

        if any(keyword in column_name_lower for keyword in ['image', 'img', 'pic', 'avatar', '图片', '头像']):
            return 'VARCHAR'

        if any(keyword in column_name_lower for keyword in ['price', 'amount', 'cost', '费用', '价格', '金额']):
            return 'DECIMAL'

        if any(keyword in column_name_lower for keyword in ['count', 'num', 'number', 'quantity', '数量']):
            return 'INT'

        if any(keyword in column_name_lower for keyword in ['status', 'state', 'type', '类型', '状态']):
            return 'VARCHAR'

        if any(keyword in column_name_lower for keyword in ['description', 'desc', 'content', '详情', '描述', '内容']):
            return 'TEXT'

        if any(keyword in column_name_lower for keyword in ['date', 'time', '创建', '修改', '日期', '时间']):
            return 'DATETIME'

        if any(keyword in column_name_lower for keyword in ['bool', 'is_', 'has_', 'enable', 'disable', '是否', '启用', '禁用']):
            return 'BOOLEAN'

        # 根据描述推断类型
        if any(keyword in description_lower for keyword in ['邮箱', '邮件']):
            return 'VARCHAR'

        if any(keyword in description_lower for keyword in ['电话', '手机']):
            return 'VARCHAR'

        if any(keyword in description_lower for keyword in ['价格', '金额']):
            return 'DECIMAL'

        if any(keyword in description_lower for keyword in ['描述', '内容', '详情']):
            return 'TEXT'

        # 默认类型
        return 'VARCHAR'

    def _get_column_length(self, data_type: str) -> Optional[int]:
        """获取列长度"""
        type_length_mapping = {
            'VARCHAR': 255,
            'CHAR': 50,
            'DECIMAL': '10,2'
        }

        return type_length_mapping.get(data_type)

    def _add_foreign_keys(self, tables: List[Table], relationships: List[Relationship]):
        """添加外键关系"""
        # 创建表名到表的映射
        table_map = {table.name: table for table in tables}

        for rel in relationships:
            source_table = table_map.get(rel.source_entity.lower())
            target_table = table_map.get(rel.target_entity.lower())

            if not source_table or not target_table:
                continue

            # 生成外键列名
            fk_column_name = f"{rel.target_entity.lower()}_id"

            # 为源表添加外键列
            fk_column = Column(
                name=fk_column_name,
                data_type=DataType.BIGINT,
                length=None,
                nullable=True,  # 外键通常可为空
                primary_key=False,
                auto_increment=False,
                default=None,
                comment=f"{rel.target_entity}外键"
            )

            # 检查是否已存在该列
            if not any(col.name == fk_column_name for col in source_table.columns):
                source_table.columns.append(fk_column)

            # 添加外键约束
            fk_constraint = f"FOREIGN KEY ({fk_column_name}) REFERENCES {target_table.name} (id)"
            source_table.foreign_keys.append(fk_constraint)

            # 生成索引建议
            index_name = f"idx_{source_table.name}_{fk_column_name}"
            source_table.indexes.append(f"CREATE INDEX {index_name} ON {source_table.name} ({fk_column_name})")

    def _generate_sql_statements(self, tables: List[Table], db_name: str) -> List[str]:
        """生成 SQL 建表语句"""
        statements = [
            f"-- 数据库: {db_name}",
            f"-- 自动生成于 {self._get_current_time()}",
            ""
        ]

        # 添加数据库选择语句
        statements.append(f"USE `{db_name}`;")
        statements.append("")

        # 生成建表语句
        for table in tables:
            statements.append(self._generate_create_table_sql(table))
            statements.append("")

        return statements

    def _generate_create_table_sql(self, table: Table) -> str:
        """生成单个建表语句"""
        sql_lines = [f"CREATE TABLE `{table.name}` ("]
        column_definitions = []

        # 添加列定义
        for column in table.columns:
            col_def = f"  `{column.name}` {column.data_type.value}"

            # 添加长度
            if column.length and 'VARCHAR' in column.data_type.value:
                col_def += f"({column.length})"
            elif column.length and 'DECIMAL' in column.data_type.value:
                col_def += f"({column.length})"

            # 添加约束
            if not column.nullable:
                col_def += " NOT NULL"

            if column.primary_key:
                col_def += " PRIMARY KEY"

            if column.auto_increment:
                col_def += " AUTO_INCREMENT"

            if column.default:
                col_def += f" DEFAULT {column.default}"

            # 添加注释
            if column.comment:
                col_def += f" COMMENT '{column.comment}'"

            column_definitions.append(col_def)

        # 添加主键约束（如果列定义中没有）
        primary_keys = [col.name for col in table.columns if col.primary_key]
        if primary_keys and not any("PRIMARY KEY" in col_def for col_def in column_definitions):
            column_definitions.append(f"  PRIMARY KEY (`{'`, `'.join(primary_keys)}`)")

        # 添加外键约束
        if table.foreign_keys:
            column_definitions.extend([f"  {fk}" for fk in table.foreign_keys])

        sql_lines.append(",\n".join(column_definitions))

        # 添加表注释
        if table.comment:
            sql_lines.append(f") COMMENT='{table.comment}';")
        else:
            sql_lines.append(");")

        return "\n".join(sql_lines)

    def _get_current_time(self) -> str:
        """获取当前时间"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def generate_index_statements(self, tables: List[Table]) -> List[str]:
        """生成索引语句"""
        statements = []

        for table in tables:
            if table.indexes:
                statements.extend(table.indexes)
                statements.append("")

        return statements

    def optimize_sql(self, sql_statements: List[str]) -> Dict[str, Any]:
        """优化 SQL 语句"""
        optimization_result = {
            "optimized_sql": sql_statements.copy(),
            "suggestions": [],
            "indexes": [],
            "performance_tips": []
        }

        # 分析 SQL 并提供建议
        all_sql = "\n".join(sql_statements)

        # 索引建议
        optimization_result["suggestions"].append("考虑为经常查询的字段添加索引")
        optimization_result["performance_tips"].extend([
            "主键自动创建索引",
            "外键字段建议创建索引",
            "经常用于 WHERE 条件的字段建议创建索引"
        ])

        # 性能优化建议
        if "TEXT" in all_sql:
            optimization_result["performance_tips"].append("TEXT 类型字段较多，考虑分表或使用单独的内容表")

        if "VARCHAR(255)" in all_sql:
            optimization_result["suggestions"].append("部分 VARCHAR(255) 字段可能可以减少长度")

        return optimization_result


# 创建全局实例
sql_generator = SQLGenerator()