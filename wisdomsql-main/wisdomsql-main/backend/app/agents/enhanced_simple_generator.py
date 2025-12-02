"""
增强型SQL生成器简化版本
专门用于测试核心功能
"""

import re
import json
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import logging

from app.models.schemas import (
    DatabaseSchema, Table, Column, DataType,
    Entity, Relationship, ERModel
)

logger = logging.getLogger(__name__)


class EnhancedSimpleGenerator:
    """增强型SQL生成器简化版本"""

    def __init__(self):
        # 业务领域知识库
        self.domain_patterns = {
            '电商': {
                'entities': {
                    '用户': {
                        'attributes': [
                            {'name': 'username', 'type': 'VARCHAR(50)', 'required': True, 'unique': True},
                            {'name': 'email', 'type': 'VARCHAR(100)', 'required': True, 'unique': True},
                            {'name': 'phone', 'type': 'VARCHAR(20)', 'required': False},
                            {'name': 'password_hash', 'type': 'VARCHAR(255)', 'required': True},
                            {'name': 'status', 'type': 'VARCHAR(20)', 'required': True, 'default': 'active'},
                            {'name': 'register_time', 'type': 'DATETIME', 'required': True}
                        ]
                    },
                    '商品': {
                        'attributes': [
                            {'name': 'name', 'type': 'VARCHAR(200)', 'required': True},
                            {'name': 'description', 'type': 'TEXT', 'required': False},
                            {'name': 'price', 'type': 'DECIMAL(10,2)', 'required': True},
                            {'name': 'stock', 'type': 'INT', 'required': True, 'default': '0'},
                            {'name': 'sku', 'type': 'VARCHAR(100)', 'required': True, 'unique': True},
                            {'name': 'status', 'type': 'VARCHAR(20)', 'required': True, 'default': 'active'}
                        ]
                    },
                    '订单': {
                        'attributes': [
                            {'name': 'order_no', 'type': 'VARCHAR(50)', 'required': True, 'unique': True},
                            {'name': 'user_id', 'type': 'BIGINT', 'required': True},
                            {'name': 'total_amount', 'type': 'DECIMAL(10,2)', 'required': True},
                            {'name': 'status', 'type': 'VARCHAR(20)', 'required': True, 'default': 'pending'},
                            {'name': 'created_time', 'type': 'DATETIME', 'required': True}
                        ]
                    },
                    '分类': {
                        'attributes': [
                            {'name': 'name', 'type': 'VARCHAR(100)', 'required': True},
                            {'name': 'parent_id', 'type': 'BIGINT', 'required': False},
                            {'name': 'level', 'type': 'INT', 'required': True, 'default': '1'},
                            {'name': 'sort_order', 'type': 'INT', 'required': True, 'default': '0'}
                        ]
                    }
                },
                'relationships': [
                    {'source': '用户', 'target': '订单', 'type': 'one-to-many'},
                    {'source': '分类', 'target': '商品', 'type': 'one-to-many'},
                    {'source': '用户', 'target': '商品', 'type': 'many-to-many', 'table': '用户商品收藏'}
                ]
            },
            '博客': {
                'entities': {
                    '用户': {
                        'attributes': [
                            {'name': 'username', 'type': 'VARCHAR(50)', 'required': True, 'unique': True},
                            {'name': 'email', 'type': 'VARCHAR(100)', 'required': True},
                            {'name': 'bio', 'type': 'TEXT', 'required': False}
                        ]
                    },
                    '文章': {
                        'attributes': [
                            {'name': 'title', 'type': 'VARCHAR(200)', 'required': True},
                            {'name': 'content', 'type': 'LONGTEXT', 'required': True},
                            {'name': 'slug', 'type': 'VARCHAR(200)', 'required': True, 'unique': True},
                            {'name': 'view_count', 'type': 'INT', 'required': True, 'default': '0'},
                            {'name': 'status', 'type': 'VARCHAR(20)', 'required': True, 'default': 'draft'}
                        ]
                    },
                    '分类': {
                        'attributes': [
                            {'name': 'name', 'type': 'VARCHAR(100)', 'required': True},
                            {'name': 'description', 'type': 'TEXT', 'required': False}
                        ]
                    },
                    '评论': {
                        'attributes': [
                            {'name': 'content', 'type': 'TEXT', 'required': True},
                            {'name': 'user_id', 'type': 'BIGINT', 'required': True},
                            {'name': 'article_id', 'type': 'BIGINT', 'required': True},
                            {'name': 'status', 'type': 'VARCHAR(20)', 'required': True, 'default': 'approved'}
                        ]
                    }
                },
                'relationships': [
                    {'source': '用户', 'target': '文章', 'type': 'one-to-many'},
                    {'source': '文章', 'target': '评论', 'type': 'one-to-many'},
                    {'source': '分类', 'target': '文章', 'type': 'many-to-many', 'table': '文章分类'}
                ]
            },
            '企业管理': {
                'entities': {
                    '员工': {
                        'attributes': [
                            {'name': 'employee_no', 'type': 'VARCHAR(50)', 'required': True, 'unique': True},
                            {'name': 'name', 'type': 'VARCHAR(50)', 'required': True},
                            {'name': 'email', 'type': 'VARCHAR(100)', 'required': True, 'unique': True},
                            {'name': 'department_id', 'type': 'BIGINT', 'required': True},
                            {'name': 'position_id', 'type': 'BIGINT', 'required': True},
                            {'name': 'hire_date', 'type': 'DATE', 'required': True},
                            {'name': 'salary', 'type': 'DECIMAL(10,2)', 'required': False},
                            {'name': 'status', 'type': 'VARCHAR(20)', 'required': True, 'default': 'active'}
                        ]
                    },
                    '部门': {
                        'attributes': [
                            {'name': 'name', 'type': 'VARCHAR(100)', 'required': True},
                            {'name': 'parent_id', 'type': 'BIGINT', 'required': False},
                            {'name': 'manager_id', 'type': 'BIGINT', 'required': False},
                            {'name': 'description', 'type': 'TEXT', 'required': False}
                        ]
                    },
                    '职位': {
                        'attributes': [
                            {'name': 'name', 'type': 'VARCHAR(100)', 'required': True},
                            {'name': 'level', 'type': 'INT', 'required': True, 'default': '1'},
                            {'name': 'description', 'type': 'TEXT', 'required': False}
                        ]
                    }
                },
                'relationships': [
                    {'source': '部门', 'target': '员工', 'type': 'one-to-many'},
                    {'source': '职位', 'target': '员工', 'type': 'one-to-many'},
                    {'source': '员工', 'target': '部门', 'type': 'many-to-one'}
                ]
            }
        }

    async def analyze_and_generate_sql(self, user_description: str, db_name: str = "enhanced_db") -> DatabaseSchema:
        """
        分析用户描述并生成增强SQL

        Args:
            user_description: 用户描述
            db_name: 数据库名称

        Returns:
            DatabaseSchema: 数据库架构
        """
        logger.info(f"开始增强SQL分析: {user_description[:50]}...")

        # 1. 检测业务领域
        domain = self._detect_domain(user_description)
        logger.info(f"检测到业务领域: {domain}")

        # 2. 提取实体
        entities = self._extract_entities(user_description, domain)
        logger.info(f"提取到实体数量: {len(entities)}")

        # 3. 推断关系
        relationships = self._infer_relationships(entities, domain)
        logger.info(f"推断到关系数量: {len(relationships)}")

        # 4. 生成辅助表
        additional_entities = self._generate_auxiliary_tables(entities, relationships, domain)
        all_entities = entities + additional_entities

        # 5. 构建E-R模型
        er_model = ERModel(
            name=f"增强生成_{domain}模型",
            description=user_description,
            entities=all_entities,
            relationships=relationships
        )

        # 6. 生成SQL
        database_schema = self._generate_sql_from_er_model(er_model, db_name)

        logger.info(f"增强SQL生成完成，共 {len(all_entities)} 个表")

        return database_schema

    def _detect_domain(self, description: str) -> str:
        """检测业务领域"""
        description_lower = description.lower()

        domain_keywords = {
            '电商': ['电商', '商城', '订单', '商品', '购物车', '支付', '库存'],
            '博客': ['博客', '文章', '评论', '发布', '分类', '标签'],
            '企业管理': ['企业', '员工', '部门', '人事', '考勤', '薪资', '审批']
        }

        max_score = 0
        detected_domain = '通用'

        for domain, keywords in domain_keywords.items():
            score = sum(1 for keyword in keywords if keyword in description_lower)
            if score > max_score:
                max_score = score
                detected_domain = domain

        return detected_domain

    def _extract_entities(self, description: str, domain: str) -> List[Entity]:
        """提取实体"""
        entities = []
        description_lower = description.lower()

        if domain in self.domain_patterns:
            domain_info = self.domain_patterns[domain]

            for entity_name, entity_info in domain_info['entities'].items():
                # 检查描述中是否提到该实体
                if self._entity_mentioned(description_lower, entity_name):
                    # 构建属性列表
                    attributes = []

                    # 添加基础属性
                    base_attributes = [
                        {'name': 'id', 'type': 'BIGINT', 'primary_key': True, 'auto_increment': True, 'required': True, 'description': '主键ID'},
                        {'name': 'created_at', 'type': 'DATETIME', 'required': True, 'description': '创建时间'},
                        {'name': 'updated_at', 'type': 'DATETIME', 'required': True, 'description': '更新时间'}
                    ]
                    attributes.extend(base_attributes)

                    # 添加领域特定属性
                    for attr_info in entity_info['attributes']:
                        # 确保默认值是字符串
                        if 'default' in attr_info and isinstance(attr_info['default'], (int, float, bool)):
                            attr_info['default'] = str(attr_info['default'])

                        attributes.append({
                            'name': attr_info['name'],
                            'type': attr_info['type'],
                            'description': attr_info.get('description', f'{entity_name}的{attr_info["name"]}'),
                            'required': attr_info.get('required', False),
                            'primary_key': attr_info.get('primary_key', False),
                            'auto_increment': attr_info.get('auto_increment', False),
                            'default': attr_info.get('default'),
                            'unique': attr_info.get('unique', False)
                        })

                    entity = Entity(
                        name=self._get_entity_table_name(entity_name),
                        description=f'{entity_name}信息表',
                        attributes=attributes,
                        primary_key='id'
                    )
                    entities.append(entity)

        # 如果没有识别到实体，创建默认实体
        if not entities:
            default_entity = Entity(
                name='example',
                description='示例表',
                attributes=[
                    {'name': 'id', 'type': 'BIGINT', 'primary_key': True, 'auto_increment': True, 'required': True, 'description': '主键ID'},
                    {'name': 'name', 'type': 'VARCHAR(100)', 'required': True, 'description': '名称'},
                    {'name': 'description', 'type': 'TEXT', 'required': False, 'description': '描述'},
                    {'name': 'created_at', 'type': 'DATETIME', 'required': True, 'description': '创建时间'}
                ],
                primary_key='id'
            )
            entities.append(default_entity)

        return entities

    def _entity_mentioned(self, description: str, entity_name: str) -> bool:
        """检查实体是否被提到"""
        entity_keywords = {
            '用户': ['用户', '客户', '顾客', '会员', 'user', 'customer'],
            '商品': ['商品', '产品', '货物', 'item', 'product', 'goods'],
            '订单': ['订单', '订购', '采购', 'order', 'purchase'],
            '分类': ['分类', '类别', '种类', 'category', 'classification'],
            '文章': ['文章', '博客', '帖子', 'post', 'article', 'blog'],
            '评论': ['评论', '评价', 'review', 'comment', 'feedback'],
            '员工': ['员工', '职员', '雇员', 'employee', 'staff', 'personnel'],
            '部门': ['部门', '科室', 'unit', 'department', 'division']
        }

        keywords = entity_keywords.get(entity_name, [entity_name])
        return any(keyword in description for keyword in keywords)

    def _get_entity_table_name(self, entity_name: str) -> str:
        """获取实体表名"""
        mapping = {
            '用户': 'user',
            '商品': 'product',
            '订单': 'order',
            '分类': 'category',
            '文章': 'post',
            '评论': 'comment',
            '员工': 'employee',
            '部门': 'department'
        }
        return mapping.get(entity_name, entity_name.lower())

    def _infer_relationships(self, entities: List[Entity], domain: str) -> List[Relationship]:
        """推断关系"""
        relationships = []

        if domain in self.domain_patterns:
            domain_relationships = self.domain_patterns[domain]['relationships']

            for rel_info in domain_relationships:
                source_table = self._get_entity_table_name(rel_info['source'])
                target_table = self._get_entity_table_name(rel_info['target'])

                source_entity = next((e for e in entities if e.name == source_table), None)
                target_entity = next((e for e in entities if e.name == target_table), None)

                if source_entity and target_entity:
                    relationship = Relationship(
                        source_entity=source_entity.name,
                        target_entity=target_entity.name,
                        relationship_type=rel_info['type'],
                        description=f"{rel_info['source']}到{rel_info['target']}的{rel_info['type']}关系"
                    )
                    relationships.append(relationship)

        return relationships

    def _generate_auxiliary_tables(self, entities: List[Entity], relationships: List[Relationship], domain: str) -> List[Entity]:
        """生成辅助表"""
        auxiliary_tables = []

        # 为多对多关系生成中间表
        many_to_many_rels = [rel for rel in relationships if rel.relationship_type == 'many-to-many']

        for rel in many_to_many_rels:
            # 中间表名
            middle_table_name = f"{rel.source_entity}_{rel.target_entity}"

            middle_table = Entity(
                name=middle_table_name,
                description=f"{rel.source_entity}和{rel.target_entity}的关联表",
                attributes=[
                    {'name': 'id', 'type': 'BIGINT', 'primary_key': True, 'auto_increment': True, 'required': True, 'description': '主键ID'},
                    {'name': f'{rel.source_entity}_id', 'type': 'BIGINT', 'required': True, 'description': f'{rel.source_entity}ID'},
                    {'name': f'{rel.target_entity}_id', 'type': 'BIGINT', 'required': True, 'description': f'{rel.target_entity}ID'},
                    {'name': 'created_at', 'type': 'DATETIME', 'required': True, 'description': '创建时间'}
                ],
                primary_key='id'
            )
            auxiliary_tables.append(middle_table)

        # 生成系统配置表
        if domain in ['电商', '企业管理']:
            config_table = Entity(
                name='system_config',
                description='系统配置表',
                attributes=[
                    {'name': 'id', 'type': 'BIGINT', 'primary_key': True, 'auto_increment': True, 'required': True, 'description': '主键ID'},
                    {'name': 'config_key', 'type': 'VARCHAR(100)', 'required': True, 'unique': True, 'description': '配置键'},
                    {'name': 'config_value', 'type': 'TEXT', 'required': False, 'description': '配置值'},
                    {'name': 'config_type', 'type': 'VARCHAR(20)', 'required': True, 'default': 'string', 'description': '配置类型'},
                    {'name': 'description', 'type': 'VARCHAR(500)', 'required': False, 'description': '描述'},
                    {'name': 'created_at', 'type': 'DATETIME', 'required': True, 'description': '创建时间'}
                ],
                primary_key='id'
            )
            auxiliary_tables.append(config_table)

        return auxiliary_tables

    def _generate_sql_from_er_model(self, er_model: ERModel, db_name: str) -> DatabaseSchema:
        """从E-R模型生成SQL"""
        tables = []

        # 转换实体为表
        for entity in er_model.entities:
            table = self._entity_to_table(entity)
            tables.append(table)

        # 处理关系
        self._process_relationships(tables, er_model.relationships)

        # 生成SQL语句
        sql_statements = self._generate_sql_statements(tables, db_name)

        return DatabaseSchema(
            name=db_name,
            description=f"增强型AI生成的{er_model.description}数据库",
            tables=tables,
            sql_statements=sql_statements
        )

    def _entity_to_table(self, entity: Entity) -> Table:
        """将实体转换为表"""
        columns = []

        for attr in entity.attributes:
            # 数据类型转换
            data_type = self._convert_data_type(attr['type'])

            column = Column(
                name=attr['name'],
                data_type=data_type,
                length=self._get_type_length(attr['type']),
                nullable=not attr.get('required', False),
                primary_key=attr.get('primary_key', False),
                auto_increment=attr.get('auto_increment', False),
                default=attr.get('default'),
                comment=attr.get('description', f"{entity.name}的{attr['name']}")
            )
            columns.append(column)

        return Table(
            name=entity.name,
            comment=entity.description,
            columns=columns,
            indexes=[],
            foreign_keys=[]
        )

    def _convert_data_type(self, type_str: str) -> DataType:
        """转换数据类型"""
        type_mapping = {
            'BIGINT': DataType.BIGINT,
            'INT': DataType.INT,
            'VARCHAR': DataType.VARCHAR,
            'TEXT': DataType.TEXT,
            'LONGTEXT': DataType.TEXT,
            'DECIMAL': DataType.DECIMAL,
            'DATETIME': DataType.DATETIME,
            'DATE': DataType.DATE,
            'BOOLEAN': DataType.BOOLEAN,
            'TINYINT': DataType.BOOLEAN
        }

        # 提取基础类型
        if '(' in type_str:
            base_type = type_str.split('(')[0]
        else:
            base_type = type_str

        return type_mapping.get(base_type.upper(), DataType.VARCHAR)

    def _get_type_length(self, type_str: str) -> Optional[int]:
        """获取类型长度"""
        if '(' in type_str and ')' in type_str:
            length_part = type_str.split('(')[1].split(')')[0]
            try:
                return int(length_part)
            except ValueError:
                pass
        return None

    def _process_relationships(self, tables: List[Table], relationships: List[Relationship]):
        """处理关系，添加外键"""
        table_map = {table.name: table for table in tables}

        for rel in relationships:
            source_table = table_map.get(rel.source_entity)
            target_table = table_map.get(rel.target_entity)

            if source_table and target_table:
                if rel.relationship_type == 'one-to-many':
                    # 为源表添加外键
                    fk_column_name = f"{rel.target_entity}_id"
                    fk_column = Column(
                        name=fk_column_name,
                        data_type=DataType.BIGINT,
                        nullable=True,
                        primary_key=False,
                        auto_increment=False,
                        default=None,
                        comment=f"{rel.target_entity}外键"
                    )
                    source_table.columns.append(fk_column)

                    # 添加外键约束
                    fk_constraint = f"FOREIGN KEY ({fk_column_name}) REFERENCES {target_table.name} (id)"
                    source_table.foreign_keys.append(fk_constraint)

    def _generate_sql_statements(self, tables: List[Table], db_name: str) -> List[str]:
        """生成SQL语句"""
        statements = []

        # 文件头
        statements.extend([
            f"-- 数据库: {db_name}",
            f"-- 增强型AI生成于 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"-- 生成器: Enhanced Simple Generator (Claude Level)",
            "",
            f"CREATE DATABASE IF NOT EXISTS `{db_name}` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;",
            f"USE `{db_name}`;",
            ""
        ])

        # 建表语句
        for table in tables:
            create_sql = self._generate_create_table_sql(table)
            statements.extend([create_sql, ""])

        return statements

    def _generate_create_table_sql(self, table: Table) -> str:
        """生成建表语句"""
        sql_lines = [f"CREATE TABLE `{table.name}` ("]
        column_definitions = []

        # 添加列定义
        for column in table.columns:
            col_def = f"  `{column.name}` {column.data_type.value}"

            # 添加长度
            if column.length and column.data_type in [DataType.VARCHAR, DataType.DECIMAL]:
                if column.data_type == DataType.DECIMAL:
                    col_def += f"({column.length})"
                else:
                    col_def += f"({column.length})"

            # 添加约束
            if not column.nullable:
                col_def += " NOT NULL"

            if column.primary_key:
                col_def += " PRIMARY KEY"

            if column.auto_increment:
                col_def += " AUTO_INCREMENT"

            if column.default:
                if column.default.upper() in ['CURRENT_TIMESTAMP', 'NULL']:
                    col_def += f" DEFAULT {column.default}"
                else:
                    col_def += f" DEFAULT '{column.default}'"

            # 添加注释
            if column.comment:
                safe_comment = str(column.comment).replace("'", "''")
                col_def += f" COMMENT '{safe_comment}'"

            column_definitions.append(col_def)

        # 添加外键约束
        if table.foreign_keys:
            column_definitions.extend([f"  {fk}" for fk in table.foreign_keys])

        sql_lines.append(",\n".join(column_definitions))

        # 添加表选项
        table_options = []
        if table.comment:
            safe_comment = str(table.comment).replace("'", "''")
            table_options.append(f" COMMENT='{safe_comment}'")

        table_options.extend([
            " ENGINE=InnoDB",
            " DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci"
        ])

        sql_lines.append(")".join(table_options) + ";")

        return "\n".join(sql_lines)


# 创建全局实例
enhanced_simple_generator = EnhancedSimpleGenerator()