from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class RequestType(str, Enum):
    CREATE_DATABASE = "create_database"
    MODIFY_TABLE = "modify_table"
    ANALYZE_WORKFLOW = "analyze_workflow"
    DATABASE_DESIGN = "database_design"  # 添加数据库设计类型


class DataType(str, Enum):
    INT = "INT"
    BIGINT = "BIGINT"
    VARCHAR = "VARCHAR"
    TEXT = "TEXT"
    DECIMAL = "DECIMAL"
    DATE = "DATE"
    DATETIME = "DATETIME"
    BOOLEAN = "BOOLEAN"
    JSON = "JSON"


class Entity(BaseModel):
    """实体模型"""
    name: str = Field(..., description="实体名称")
    description: Optional[str] = Field(None, description="实体描述")
    attributes: List[Dict[str, Any]] = Field(default_factory=list, description="属性列表")
    primary_key: Optional[str] = Field(None, description="主键")


class Relationship(BaseModel):
    """关系模型"""
    source_entity: str = Field(..., description="源实体")
    target_entity: str = Field(..., description="目标实体")
    relationship_type: str = Field(..., description="关系类型: one-to-one, one-to-many, many-to-many")
    description: Optional[str] = Field(None, description="关系描述")


class ERModel(BaseModel):
    """E-R 模型"""
    name: str = Field(..., description="模型名称")
    description: str = Field(..., description="模型描述")
    entities: List[Entity] = Field(..., description="实体列表")
    relationships: List[Relationship] = Field(..., description="关系列表")
    mermaid_diagram: Optional[str] = Field(None, description="Mermaid 图表代码")


class Column(BaseModel):
    """数据库列模型"""
    name: str = Field(..., description="列名")
    data_type: DataType = Field(..., description="数据类型")
    length: Optional[int] = Field(None, description="长度")
    nullable: bool = Field(True, description="是否可空")
    primary_key: bool = Field(False, description="是否主键")
    auto_increment: bool = Field(False, description="是否自增")
    default: Optional[str] = Field(None, description="默认值")
    comment: Optional[str] = Field(None, description="注释")


class Table(BaseModel):
    """数据库表模型"""
    name: str = Field(..., description="表名")
    comment: Optional[str] = Field(None, description="表注释")
    columns: List[Column] = Field(..., description="列列表")
    indexes: List[str] = Field(default_factory=list, description="索引列表")
    foreign_keys: List[str] = Field(default_factory=list, description="外键列表")


class DatabaseSchema(BaseModel):
    """数据库架构"""
    name: str = Field(..., description="数据库名称")
    description: str = Field(..., description="数据库描述")
    tables: List[Table] = Field(..., description="表列表")
    sql_statements: List[str] = Field(..., description="SQL 建表语句")


class UserRequest(BaseModel):
    """用户请求"""
    request_type: RequestType = Field(default=RequestType.DATABASE_DESIGN, description="请求类型")
    user_input: str = Field(..., description="用户输入的自然语言需求")
    context: Optional[Dict[str, Any]] = Field(default_factory=dict, description="上下文信息")
    requirements: Optional[Dict[str, Any]] = Field(default_factory=dict, description="额外需求")


class AnalysisResult(BaseModel):
    """需求分析结果"""
    entities: List[Entity] = Field(..., description="识别的实体")
    relationships: List[Relationship] = Field(..., description="识别的关系")
    business_rules: List[str] = Field(default_factory=list, description="业务规则")
    constraints: List[str] = Field(default_factory=list, description="约束条件")
    data_flow: Optional[str] = Field(None, description="数据流描述")


class Project(BaseModel):
    """项目模型"""
    id: Optional[str] = Field(None, description="项目ID")
    name: str = Field(..., description="项目名称")
    description: str = Field(..., description="项目描述")
    user_request: UserRequest = Field(..., description="用户原始需求")
    analysis_result: Optional[AnalysisResult] = Field(None, description="分析结果")
    er_model: Optional[ERModel] = Field(None, description="E-R模型")
    database_schema: Optional[DatabaseSchema] = Field(None, description="数据库架构")
    python_code: Optional[str] = Field(None, description="生成的Python代码")
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.now, description="更新时间")


class GenerationResponse(BaseModel):
    """生成响应"""
    success: bool = Field(..., description="是否成功")
    message: str = Field(..., description="消息")
    project: Optional[Project] = Field(None, description="项目信息")
    suggestions: List[str] = Field(default_factory=list, description="建议")
    analysis_result: Optional[Dict[str, Any]] = Field(None, description="分析结果")


class ChatMessage(BaseModel):
    """聊天消息"""
    role: str = Field(..., description="角色: user, assistant, system")
    content: str = Field(..., description="消息内容")
    timestamp: datetime = Field(default_factory=datetime.now, description="时间戳")


class ChatSession(BaseModel):
    """聊天会话"""
    session_id: str = Field(..., description="会话ID")
    project_id: str = Field(..., description="项目ID")
    messages: List[ChatMessage] = Field(default_factory=list, description="消息历史")
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.now, description="更新时间")