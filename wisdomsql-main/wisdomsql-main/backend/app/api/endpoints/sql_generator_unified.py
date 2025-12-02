"""
统一SQL生成器 API 端点
Unified SQL Generator API Endpoint

修复版本：
- 统一API接口
- 完善错误处理
- 优化数据类型映射
- 增强SQL生成逻辑
"""

from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional, Union
from datetime import datetime
import logging
import re

logger = logging.getLogger(__name__)

# 数据模型定义
class ColumnRequest(BaseModel):
    name: str = Field(..., description="列名")
    data_type: str = Field("VARCHAR", description="数据类型")
    length: Optional[Union[int, str]] = Field(None, description="长度")
    nullable: bool = Field(True, description="是否可为空")
    primary_key: bool = Field(False, description="是否为主键")
    auto_increment: bool = Field(False, description="是否自增")
    default: Optional[str] = Field(None, description="默认值")
    comment: Optional[str] = Field(None, description="注释")

class TableRequest(BaseModel):
    name: str = Field(..., description="表名")
    comment: Optional[str] = Field(None, description="表注释")
    columns: List[ColumnRequest] = Field(..., description="列定义")
    indexes: Optional[List[Union[str, Dict[str, Any]]]] = Field(default_factory=list, description="索引")
    foreign_keys: Optional[List[Union[str, Dict[str, Any]]]] = Field(default_factory=list, description="外键")

class SQLGenerateRequest(BaseModel):
    tables: List[TableRequest] = Field(..., description="表列表")
    db_name: str = Field("generated_db", description="数据库名")
    db_type: str = Field("mysql", description="数据库类型")

class SmartGenerateRequest(BaseModel):
    user_description: str = Field(..., description="用户描述")
    db_name: str = Field("generated_db", description="数据库名")
    db_type: str = Field("mysql", description="数据库类型")

class DatabaseSchema(BaseModel):
    name: str
    description: str
    tables: List[Dict[str, Any]]
    sql_statements: List[str]
    metadata: Optional[Dict[str, Any]] = None

router = APIRouter()

class UnifiedSQLGenerator:
    """统一SQL生成器"""

    def __init__(self):
        # 完整的数据类型映射
        self.type_mappings = {
            'mysql': {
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
            },
            'postgresql': {
                'INT': 'INTEGER',
                'BIGINT': 'BIGINT',
                'SMALLINT': 'SMALLINT',
                'VARCHAR': 'VARCHAR',
                'CHAR': 'CHAR',
                'TEXT': 'TEXT',
                'DECIMAL': 'DECIMAL',
                'FLOAT': 'FLOAT',
                'DOUBLE': 'DOUBLE PRECISION',
                'DATE': 'DATE',
                'DATETIME': 'TIMESTAMP',
                'TIMESTAMP': 'TIMESTAMP',
                'TIME': 'TIME',
                'BOOLEAN': 'BOOLEAN',
                'JSON': 'JSON'
            }
        }

        # 智能数据类型推断规则
        self.type_inference_rules = {
            'id_pattern': [r'id$', r'.*_id$', r'.*Id$'],
            'name_pattern': [r'name$', r'.*_name$', r'.*Name$', r'username', r'title'],
            'email_pattern': [r'email', r'.*email$', r'.*Email$'],
            'phone_pattern': [r'phone', r'tel', r'mobile', r'.*phone$'],
            'price_pattern': [r'price', r'cost', r'amount', r'money', r'.*price$'],
            'time_pattern': [r'time$', r'.*_time$', r'.*_at$', r'created_at', r'updated_at'],
            'date_pattern': [r'date$', r'.*_date$', r'.*Date$', r'birthday'],
            'description_pattern': [r'description', r'desc', r'content', r'remark', r'comment'],
            'status_pattern': [r'status', r'state', r'.*status$', r'.*State$'],
            'boolean_pattern': [r'is_.*', r'has_.*', r'can_.*', r'.*_flag$', r'enabled']
        }

    def generate_sql(self, request: SQLGenerateRequest) -> DatabaseSchema:
        """生成SQL语句"""
        try:
            self._validate_request(request)

            sql_statements = []
            metadata = {
                'generated_at': datetime.now().isoformat(),
                'generator': 'UnifiedSQLGenerator',
                'db_type': request.db_type,
                'tables_count': len(request.tables)
            }

            # 添加头部注释
            sql_statements.extend(self._generate_header(request, metadata))

            # 生成建表语句
            tables_data = []
            for table in request.tables:
                table_sql = self._generate_create_table(table, request.db_type)
                sql_statements.append(table_sql)

                # 转换表数据
                table_data = self._convert_table_data(table)
                tables_data.append(table_data)

            # 生成约束语句
            for table in request.tables:
                constraints_sql = self._generate_constraints(table, request.db_type)
                sql_statements.extend(constraints_sql)

            return DatabaseSchema(
                name=request.db_name,
                description=f"由统一SQL生成器创建的数据库，包含 {len(request.tables)} 个表",
                tables=tables_data,
                sql_statements=sql_statements,
                metadata=metadata
            )

        except Exception as e:
            logger.error(f"SQL生成失败: {str(e)}")
            raise HTTPException(status_code=500, detail=f"SQL生成失败: {str(e)}")

    def smart_generate(self, request: SmartGenerateRequest) -> DatabaseSchema:
        """智能生成SQL"""
        try:
            # 分析用户描述
            entities_info = self._analyze_description(request.user_description)

            # 生成表结构
            tables = []
            for entity_name, entity_info in entities_info.items():
                table = self._generate_table_from_entity(entity_name, entity_info)
                tables.append(table)

            # 转换为生成请求
            generate_request = SQLGenerateRequest(
                tables=tables,
                db_name=request.db_name,
                db_type=request.db_type
            )

            return self.generate_sql(generate_request)

        except Exception as e:
            logger.error(f"智能SQL生成失败: {str(e)}")
            raise HTTPException(status_code=500, detail=f"智能SQL生成失败: {str(e)}")

    def _validate_request(self, request: SQLGenerateRequest):
        """验证请求参数"""
        if not request.tables:
            raise HTTPException(status_code=400, detail="至少需要一个表")

        table_names = [table.name for table in request.tables]
        if len(table_names) != len(set(table_names)):
            raise HTTPException(status_code=400, detail="表名不能重复")

        for table in request.tables:
            if not table.name or not table.columns:
                raise HTTPException(status_code=400, detail=f"表 '{table.name}' 定义不完整")

            column_names = [col.name for col in table.columns]
            if len(column_names) != len(set(column_names)):
                raise HTTPException(status_code=400, detail=f"表 '{table.name}' 中列名不能重复")

    def _generate_header(self, request: SQLGenerateRequest, metadata: Dict[str, Any]) -> List[str]:
        """生成SQL头部注释"""
        return [
            f"-- Database: {request.db_name}",
            f"-- Generated: {metadata['generated_at']}",
            f"-- Generator: {metadata['generator']}",
            f"-- Database Type: {request.db_type}",
            f"-- Tables Count: {metadata['tables_count']}",
            "",
        ]

    def _generate_create_table(self, table: TableRequest, db_type: str) -> str:
        """生成CREATE TABLE语句"""
        type_mapping = self.type_mappings.get(db_type, self.type_mappings['mysql'])

        # 表注释
        table_comment = f" COMMENT '{table.comment}'" if table.comment else ""

        # 列定义
        column_defs = []
        primary_keys = []

        for col in table.columns:
            col_def = f"  `{col.name}` {self._map_data_type(col.data_type, db_type, col.length)}"

            # 添加约束
            constraints = []

            if not col.nullable:
                constraints.append("NOT NULL")

            if col.primary_key:
                primary_keys.append(col.name)
                if col.auto_increment:
                    constraints.append("AUTO_INCREMENT")

            if col.default is not None:
                default_value = f"'{col.default}'" if isinstance(col.default, str) else col.default
                constraints.append(f"DEFAULT {default_value}")

            if constraints:
                col_def += " " + " ".join(constraints)

            # 列注释
            if col.comment:
                col_def += f" COMMENT '{col.comment}'"

            column_defs.append(col_def)

        # 主键约束
        if primary_keys:
            column_defs.append(f"  PRIMARY KEY (`{'`, `'.join(primary_keys)}`)")

        # 构建完整语句
        create_sql = f"CREATE TABLE `{table.name}` (\n"
        create_sql += ",\n".join(column_defs)
        create_sql += f"\n){table_comment};"

        return create_sql

    def _map_data_type(self, data_type: str, db_type: str, length: Optional[Union[int, str]] = None) -> str:
        """映射数据类型"""
        type_mapping = self.type_mappings.get(db_type, self.type_mappings['mysql'])
        mapped_type = type_mapping.get(data_type.upper(), 'VARCHAR')

        # 添加长度信息
        if length is not None:
            if isinstance(length, str) and ',' in length:
                # DECIMAL类型的小数位数
                return f"{mapped_type}({length})"
            elif isinstance(length, int):
                return f"{mapped_type}({length})"
            else:
                return f"{mapped_type}({length})"

        return mapped_type

    def _generate_constraints(self, table: TableRequest, db_type: str) -> List[str]:
        """生成约束语句"""
        constraints = []

        # 索引
        for index in table.indexes or []:
            if isinstance(index, str):
                index_name = f"idx_{table.name}_{index.replace(',', '_')}"
                constraints.append(f"CREATE INDEX `{index_name}` ON `{table.name}` (`{index}`);")
            elif isinstance(index, dict):
                index_name = index.get('name', f"idx_{table.name}")
                index_columns = index.get('columns', [])
                if index_columns:
                    constraints.append(f"CREATE INDEX `{index_name}` ON `{table.name}` (`{'`, `'.join(index_columns)}`);")

        # 外键
        for fk in table.foreign_keys or []:
            if isinstance(fk, str):
                # 简单外键定义
                constraints.append(f"ALTER TABLE `{table.name}` ADD FOREIGN KEY (`{fk}`) REFERENCES `users` (`id`);")
            elif isinstance(fk, dict):
                fk_name = fk.get('name', f"fk_{table.name}_{fk.get('column', 'id')}")
                fk_column = fk.get('column')
                ref_table = fk.get('references_table', 'users')
                ref_column = fk.get('references_column', 'id')
                on_delete = fk.get('on_delete', 'CASCADE')
                on_update = fk.get('on_update', 'CASCADE')

                if fk_column:
                    constraints.append(
                        f"ALTER TABLE `{table.name}` ADD CONSTRAINT `{fk_name}` "
                        f"FOREIGN KEY (`{fk_column}`) REFERENCES `{ref_table}` (`{ref_column}`) "
                        f"ON DELETE {on_delete} ON UPDATE {on_update};"
                    )

        return constraints

    def _convert_table_data(self, table: TableRequest) -> Dict[str, Any]:
        """转换表数据"""
        return {
            'name': table.name,
            'comment': table.comment,
            'columns': [
                {
                    'name': col.name,
                    'data_type': col.data_type,
                    'length': col.length,
                    'nullable': col.nullable,
                    'primary_key': col.primary_key,
                    'auto_increment': col.auto_increment,
                    'default': col.default,
                    'comment': col.comment
                }
                for col in table.columns
            ],
            'indexes': table.indexes or [],
            'foreign_keys': table.foreign_keys or []
        }

    def _analyze_description(self, description: str) -> Dict[str, Dict[str, Any]]:
        """分析用户描述，提取实体信息"""
        entities = {}

        # 简化的实体识别逻辑
        if any(keyword in description.lower() for keyword in ['用户', 'user', '客户', 'customer', '会员', 'member']):
            entities['users'] = {
                'name': 'users',
                'comment': '用户信息表',
                'columns': [
                    {'name': 'id', 'data_type': 'BIGINT', 'primary_key': True, 'auto_increment': True, 'comment': '用户ID'},
                    {'name': 'username', 'data_type': 'VARCHAR', 'length': 50, 'comment': '用户名'},
                    {'name': 'email', 'data_type': 'VARCHAR', 'length': 100, 'comment': '邮箱'},
                    {'name': 'phone', 'data_type': 'VARCHAR', 'length': 20, 'comment': '手机号'},
                    {'name': 'created_at', 'data_type': 'DATETIME', 'comment': '创建时间'},
                    {'name': 'updated_at', 'data_type': 'DATETIME', 'comment': '更新时间'}
                ],
                'indexes': ['username', 'email']
            }

        if any(keyword in description.lower() for keyword in ['订单', 'order', '购买', 'purchase']):
            entities['orders'] = {
                'name': 'orders',
                'comment': '订单信息表',
                'columns': [
                    {'name': 'id', 'data_type': 'BIGINT', 'primary_key': True, 'auto_increment': True, 'comment': '订单ID'},
                    {'name': 'user_id', 'data_type': 'BIGINT', 'comment': '用户ID'},
                    {'name': 'order_no', 'data_type': 'VARCHAR', 'length': 50, 'comment': '订单号'},
                    {'name': 'total_amount', 'data_type': 'DECIMAL', 'length': '10,2', 'comment': '总金额'},
                    {'name': 'status', 'data_type': 'VARCHAR', 'length': 20, 'comment': '订单状态'},
                    {'name': 'created_at', 'data_type': 'DATETIME', 'comment': '创建时间'}
                ],
                'indexes': ['user_id', 'order_no'],
                'foreign_keys': [{'column': 'user_id', 'references_table': 'users', 'references_column': 'id'}]
            }

        if any(keyword in description.lower() for keyword in ['产品', 'product', '商品', 'item', 'goods']):
            entities['products'] = {
                'name': 'products',
                'comment': '商品信息表',
                'columns': [
                    {'name': 'id', 'data_type': 'BIGINT', 'primary_key': True, 'auto_increment': True, 'comment': '商品ID'},
                    {'name': 'name', 'data_type': 'VARCHAR', 'length': 200, 'comment': '商品名称'},
                    {'name': 'price', 'data_type': 'DECIMAL', 'length': '10,2', 'comment': '价格'},
                    {'name': 'stock', 'data_type': 'INT', 'comment': '库存'},
                    {'name': 'description', 'data_type': 'TEXT', 'comment': '商品描述'},
                    {'name': 'created_at', 'data_type': 'DATETIME', 'comment': '创建时间'}
                ],
                'indexes': ['name']
            }

        return entities

    def _generate_table_from_entity(self, entity_name: str, entity_info: Dict[str, Any]) -> TableRequest:
        """从实体信息生成表结构"""
        columns = []
        for col_info in entity_info['columns']:
            column = ColumnRequest(**col_info)
            columns.append(column)

        return TableRequest(
            name=entity_info['name'],
            comment=entity_info.get('comment'),
            columns=columns,
            indexes=entity_info.get('indexes', []),
            foreign_keys=entity_info.get('foreign_keys', [])
        )

# 创建生成器实例
generator = UnifiedSQLGenerator()

@router.post("/generate", response_model=DatabaseSchema)
async def generate_sql(request: SQLGenerateRequest):
    """
    统一SQL生成端点
    支持从表结构生成SQL语句
    """
    return generator.generate_sql(request)

@router.post("/smart-generate", response_model=DatabaseSchema)
async def smart_generate_sql(request: SmartGenerateRequest):
    """
    智能SQL生成端点
    从自然语言描述生成表结构和SQL语句
    """
    return generator.smart_generate(request)

@router.get("/data-types")
async def get_data_types(db_type: str = "mysql"):
    """获取支持的数据类型列表"""
    return {
        'db_type': db_type,
        'data_types': list(generator.type_mappings.get(db_type, generator.type_mappings['mysql']).keys())
    }

@router.post("/validate")
async def validate_table_structure(request: SQLGenerateRequest):
    """
    验证表结构
    """
    try:
        generator._validate_request(request)
        return {'valid': True, 'message': '表结构验证通过'}
    except HTTPException:
        return {'valid': False, 'message': '表结构验证失败'}
    except Exception as e:
        return {'valid': False, 'message': f'验证出错: {str(e)}'}