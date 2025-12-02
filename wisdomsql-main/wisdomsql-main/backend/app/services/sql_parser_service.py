"""
SQL 解析服务

负责：
1. 解析 SQL 建表语句
2. 提取表结构信息
3. 识别外键关系
4. 转换为 E-R 模型数据
"""

import re
from typing import List, Dict, Any, Optional, Tuple
import logging
from app.models.schemas import Entity, Relationship

logger = logging.getLogger(__name__)


class SQLParseResult:
    """SQL 解析结果"""
    def __init__(self):
        self.tables: List[Dict[str, Any]] = []
        self.errors: List[str] = []


class ColumnInfo:
    """列信息"""
    def __init__(self):
        self.name: str = ""
        self.data_type: str = ""
        self.nullable: bool = True
        self.primary_key: bool = False
        self.default_value: Optional[str] = None
        self.comment: Optional[str] = None


class TableInfo:
    """表信息"""
    def __init__(self):
        self.name: str = ""
        self.comment: Optional[str] = None
        self.columns: List[ColumnInfo] = []
        self.primary_keys: List[str] = []
        self.foreign_keys: List[Dict[str, str]] = []


class ForeignKeyInfo:
    """外键信息"""
    def __init__(self):
        self.column_name: str = ""
        self.reference_table: str = ""
        self.reference_column: str = ""
        self.on_delete: Optional[str] = None


class SQLParserService:
    """SQL 解析服务"""

    def __init__(self):
        # SQL 关键词模式
        self.create_table_pattern = re.compile(
            r'CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?`?(\w+)`?\s*\(',
            re.IGNORECASE
        )

        self.column_pattern = re.compile(
            r'^\s*`?(\w+)`?\s+(\w+(?:\([^)]*\))?)',
            re.IGNORECASE
        )

        self.foreign_key_pattern = re.compile(
            r'FOREIGN\s+KEY\s*\(`?(\w+)`?\s*\)\s*REFERENCES\s+`?(\w+)`?\s*\(`?(\w+)`?\s*\)(?:\s+ON\s+(?:DELETE|UPDATE)\s+(\w+))?',
            re.IGNORECASE
        )

    def parse_sql(self, sql: str) -> SQLParseResult:
        """
        解析 SQL 建表语句

        Args:
            sql: SQL 语句

        Returns:
            SQLParseResult: 解析结果
        """
        result = SQLParseResult()

        try:
            logger.info("开始解析 SQL: %s", sql[:100])

            # 预处理 SQL
            processed_sql = self._preprocess_sql(sql)

            # 分割语句
            statements = self._split_sql_statements(processed_sql)

            for statement in statements:
                if not statement.strip():
                    continue

                table_info = self._parse_create_table(statement)
                if table_info:
                    result.tables.append(self._table_info_to_dict(table_info))
                    logger.info("成功解析表: %s", table_info.name)

            logger.info("SQL 解析完成，共解析出 %d 个表", len(result.tables))

        except Exception as e:
            logger.error(f"SQL 解析失败: {str(e)}")
            result.errors.append(f"解析错误: {str(e)}")

        return result

    def _preprocess_sql(self, sql: str) -> str:
        """预处理 SQL"""
        # 移除注释
        lines = []
        for line in sql.split('\n'):
            # 移除单行注释
            if '--' in line:
                line = line[:line.index('--')]
            # 移除行尾注释
            if '#' in line:
                line = line[:line.index('#')]
            lines.append(line.strip())

        return '\n'.join(lines)

    def _split_sql_statements(self, sql: str) -> List[str]:
        """分割 SQL 语句"""
        statements = []
        current_statement = ""

        for line in sql.split('\n'):
            if not line.strip():
                continue

            current_statement += line + '\n'

            # 检查是否是语句结束
            if line.strip().endswith(';'):
                statements.append(current_statement)
                current_statement = ""

        return statements

    def _parse_create_table(self, sql: str) -> Optional[TableInfo]:
        """解析 CREATE TABLE 语句"""
        try:
            # 匹配表名
            table_match = self.create_table_pattern.match(sql)
            if not table_match:
                return None

            table_name = table_match.group(1).strip('`')

            # 提取表定义部分
            table_start = sql.index('(')
            table_end = sql.rindex(')')

            if table_start >= table_end:
                return None

            table_def = sql[table_start + 1:table_end]

            table_info = TableInfo()
            table_info.name = table_name

            # 简单逐行解析
            lines = [line.strip() for line in table_def.split('\n') if line.strip()]

            for line in lines:
                line = line.rstrip(',')

                # 跳过约束定义但处理外键
                if 'FOREIGN KEY' in line.upper():
                    self._parse_foreign_key_simple(line, table_info)
                    continue
                elif any(keyword in line.upper() for keyword in [
                    'PRIMARY KEY', 'UNIQUE KEY', 'INDEX', 'KEY', 'CONSTRAINT'
                ]):
                    continue

                # 简单列解析
                column = self._parse_column_simple(line)
                if column:
                    table_info.columns.append(column)

            # 提取表注释
            table_info.comment = self._extract_table_comment(sql)

            # 识别主键
            table_info.primary_keys = [
                col.name for col in table_info.columns
                if col.primary_key
            ]

            return table_info

        except Exception as e:
            logger.error(f"解析 CREATE TABLE 失败: {str(e)}")
            return None

    def _parse_column_simple(self, line: str) -> Optional[ColumnInfo]:
        """简单列解析"""
        try:
            # 移除注释部分
            comment_pos = line.upper().find(' COMMENT ')
            if comment_pos != -1:
                comment_part = line[comment_pos:]
                line = line[:comment_pos]

            # 分割单词
            parts = line.strip().split()
            if len(parts) < 2:
                return None

            column = ColumnInfo()
            column.name = parts[0].strip('`')
            column.data_type = parts[1].upper()

            # 解析约束
            line_upper = line.upper()
            column.nullable = 'NOT NULL' not in line_upper
            column.primary_key = 'PRIMARY KEY' in line_upper
            column.auto_increment = 'AUTO_INCREMENT' in line_upper

            # 解析注释
            if comment_pos != -1:
                comment_match = re.search(r'COMMENT\s+[\'"]([^\'"]*)[\'"]', comment_part, re.IGNORECASE)
                if comment_match:
                    column.comment = comment_match.group(1)

            return column

        except Exception as e:
            logger.warning(f"简单列解析失败: {str(e)}, 行: {line}")
            return None

    def _parse_foreign_key_simple(self, line: str, table_info: TableInfo):
        """简单外键解析"""
        try:
            # 提取外键信息
            fk_match = re.search(r'FOREIGN\s+KEY\s*\(`?(\w+)`?\)\s*REFERENCES\s+`?(\w+)`?\s*\(`?(\w+)`?\)', line, re.IGNORECASE)
            if fk_match:
                table_info.foreign_keys.append({
                    'column_name': fk_match.group(1),
                    'reference_table': fk_match.group(2),
                    'reference_column': fk_match.group(3),
                    'on_delete': None
                })
        except Exception as e:
            logger.warning(f"外键解析失败: {str(e)}, 行: {line}")

    def _extract_table_comment(self, sql: str) -> Optional[str]:
        """提取表注释"""
        comment_match = re.search(r"COMMENT\s*=\s*[\'\"]([^\'\"]*)[\'\"]", sql, re.IGNORECASE)
        if comment_match:
            return comment_match.group(1)
        return None

    def _table_info_to_dict(self, table_info: TableInfo) -> Dict[str, Any]:
        """将表信息转换为字典"""
        return {
            'name': table_info.name,
            'comment': table_info.comment,
            'columns': [
                {
                    'name': col.name,
                    'data_type': col.data_type,
                    'nullable': col.nullable,
                    'primary_key': col.primary_key,
                    'auto_increment': col.auto_increment,
                    'default': col.default_value,
                    'comment': col.comment
                }
                for col in table_info.columns
            ],
            'primary_keys': table_info.primary_keys,
            'foreign_keys': table_info.foreign_keys
        }

    def parse_to_er_model(self, sql: str) -> Dict[str, Any]:
        """
        解析 SQL 并转换为 E-R 模型数据

        Args:
            sql: SQL 语句

        Returns:
            Dict: E-R 模型数据
        """
        parse_result = self.parse_sql(sql)

        if parse_result.errors:
            return {
                'success': False,
                'errors': parse_result.errors,
                'tables': []
            }

        # 转换为实体和关系
        entities = []
        relationships = []

        table_name_map = {}

        for table_data in parse_result.tables:
            # 转换为实体
            entity = Entity(
                name=table_data['name'],
                description=table_data['comment'] or f"{table_data['name']}表",
                attributes=[
                    {
                        'name': col['name'],
                        'type': col['data_type'],
                        'description': col['comment'] or f"{col['name']}字段",
                        'primary_key': col['primary_key'],
                        'auto_increment': col.get('auto_increment', False),
                        'nullable': col['nullable'],
                        'default': col.get('default')
                    }
                    for col in table_data['columns']
                ],
                primary_key=table_data['primary_keys'][0] if table_data['primary_keys'] else None
            )
            entities.append(entity)
            table_name_map[table_data['name']] = entity

        # 生成关系
        for table_data in parse_result.tables:
            for fk in table_data.get('foreign_keys', []):
                # 检查外键对应的表是否存在
                if fk['reference_table'] in table_name_map:
                    source_entity = table_name_map[table_data['name']]
                    target_entity = table_name_map[fk['reference_table']]

                    # 推断关系类型
                    relationship_type = self._infer_relationship_type(fk, table_data, table_data.get('name'))

                    relationship = Relationship(
                        source_entity=source_entity.name,
                        target_entity=target_entity.name,
                        relationship_type=relationship_type,
                        description=f"{source_entity.name} 通过 {fk['column_name']} 关联到 {target_entity.name}"
                    )
                    relationships.append(relationship)

        return {
            'success': True,
            'entities': [
                {
                    'name': entity.name,
                    'description': entity.description,
                    'attributes': entity.attributes,
                    'primary_key': entity.primary_key
                }
                for entity in entities
            ],
            'relationships': [
                {
                    'source_entity': rel.source_entity,
                    'target_entity': rel.target_entity,
                    'relationship_type': rel.relationship_type,
                    'description': rel.description
                }
                for rel in relationships
            ],
            'tables': parse_result.tables
        }

    def _infer_relationship_type(self, foreign_key: Dict[str, str], source_table: Dict, source_table_name: str) -> str:
        """推断关系类型"""
        # 这里可以根据业务规则推断更精确的关系类型
        # 目前简单返回一对多
        return "one-to-many"


# 创建全局实例
sql_parser_service = SQLParserService()