"""
SQL 生成智能体 (AI Enhanced)

负责：
1. 根据实体关系模型生成 SQL 建表语句
2. 智能识别数据类型
3. 自动生成索引和外键约束
4. AI 驱动的 SQL 优化建议
5. 智能字段命名和注释生成
"""

import re
import json
from typing import List, Dict, Any, Optional
from app.models.schemas import (
    DatabaseSchema, Table, Column, DataType,
    Entity, Relationship, ERModel
)
import logging
from datetime import datetime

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
        """AI 驱动的 SQL 语句优化"""
        optimization_result = {
            "optimized_sql": sql_statements.copy(),
            "suggestions": [],
            "indexes": [],
            "performance_tips": [],
            "security_checks": [],
            "best_practices": []
        }

        # 分析 SQL 并提供建议
        all_sql = "\n".join(sql_statements)

        # 智能索引建议
        index_suggestions = self._analyze_index_needs(all_sql)
        optimization_result["indexes"].extend(index_suggestions)

        # 性能优化建议
        performance_tips = self._analyze_performance(all_sql)
        optimization_result["performance_tips"].extend(performance_tips)

        # 安全检查
        security_checks = self._analyze_security(all_sql)
        optimization_result["security_checks"].extend(security_checks)

        # 最佳实践建议
        best_practices = self._analyze_best_practices(all_sql)
        optimization_result["best_practices"].extend(best_practices)

        # 通用建议
        optimization_result["suggestions"].append("定期执行 ANALYZE TABLE 更新统计信息")
        optimization_result["suggestions"].append("考虑使用 EXPLAIN 分析查询性能")

        return optimization_result

    def _analyze_index_needs(self, sql_content: str) -> List[str]:
        """智能分析索引需求"""
        suggestions = []

        # 提取所有字段名
        column_pattern = r'`(\w+)`\s+(\w+)'
        columns = re.findall(column_pattern, sql_content)

        # 常见需要索引的字段模式
        index_patterns = {
            'email': '邮箱字段通常需要唯一索引',
            'username': '用户名字段建议添加索引以提高登录速度',
            'status': '状态字段建议添加索引以便过滤',
            'type': '类型字段建议添加索引以便分类查询',
            'created_at': '创建时间字段建议添加索引以便时间范围查询',
            'updated_at': '更新时间字段建议添加索引以便排序',
            'foreign_key': '外键字段建议添加索引以提高关联查询性能'
        }

        for column_name, data_type in columns:
            column_lower = column_name.lower()
            for pattern, reason in index_patterns.items():
                if pattern in column_lower and pattern != 'foreign_key':
                    suggestions.append(f"建议为字段 `{column_name}` 创建索引: {reason}")
                elif '_id' in column_lower:  # 外键检测
                    suggestions.append(f"建议为外键字段 `{column_name}` 创建索引: {reason}")

        return suggestions[:5]  # 限制建议数量

    def _analyze_performance(self, sql_content: str) -> List[str]:
        """性能分析"""
        tips = []

        # 检查 TEXT 字段使用
        text_count = sql_content.upper().count('TEXT')
        if text_count > 2:
            tips.append(f"检测到 {text_count} 个 TEXT 类型字段，考虑将大文本内容分离到单独的表中")

        # 检查 VARCHAR 长度
        varchar_255_count = sql_content.upper().count('VARCHAR(255)')
        if varchar_255_count > 3:
            tips.append("多个 VARCHAR(255) 字段，建议根据实际使用情况调整长度以节省存储空间")

        # 检查 DECIMAL 字段
        if 'DECIMAL' in sql_content.upper():
            tips.append("使用 DECIMAL 类型时，确保精度和小数位数设置合理")

        # 表数量检查
        table_count = sql_content.upper().count('CREATE TABLE')
        if table_count > 10:
            tips.append("表数量较多，建议考虑数据库分库分表策略")

        return tips

    def _analyze_security(self, sql_content: str) -> List[str]:
        """安全分析"""
        checks = []

        # 检查敏感字段命名
        sensitive_fields = ['password', 'pass', 'secret', 'token', 'key']
        for field in sensitive_fields:
            if field in sql_content.lower():
                checks.append(f"检测到敏感字段 '{field}'，建议：1) 使用加密存储 2) 限制访问权限 3) 避免明文显示")

        # 检查是否有主键
        primary_key_count = sql_content.upper().count('PRIMARY KEY')
        if primary_key_count == 0:
            checks.append("警告：未检测到主键定义，每个表都应该有主键")

        return checks

    def _analyze_best_practices(self, sql_content: str) -> List[str]:
        """最佳实践分析"""
        practices = []

        # 检查命名规范
        if ' ' in sql_content:
            practices.append("建议使用下划线命名法 (snake_case) 而不是空格")

        # 检查字符集和排序规则
        if 'CHARSET' not in sql_content.upper():
            practices.append("建议指定字符集 (如 CHARSET=utf8mb4)")

        # 检查存储引擎
        if 'ENGINE=' not in sql_content.upper():
            practices.append("建议指定存储引擎 (如 ENGINE=InnoDB)")

        # 检查时间戳字段
        timestamp_fields = re.findall(r'`(\w+)`\s+TIMESTAMP', sql_content, re.IGNORECASE)
        if timestamp_fields:
            practices.append("TIMESTAMP 字段建议设置 DEFAULT CURRENT_TIMESTAMP 或 ON UPDATE CURRENT_TIMESTAMP")

        return practices


# 创建全局实例
sql_generator = SQLGenerator()