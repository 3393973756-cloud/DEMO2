"""
Python 代码生成器 API 端点
"""

from fastapi import APIRouter, HTTPException
from app.models.schemas import DatabaseSchema, Table, Column, DataType
from typing import Dict, Any, List
from pydantic import BaseModel
from datetime import datetime

router = APIRouter()

class PythonGenerateRequest(BaseModel):
    database_schema: DatabaseSchema
    options: Dict[str, Any] = None

@router.post("/generate")
async def generate_python_code(request: PythonGenerateRequest):
    """
    生成 Python 应用代码

    Args:
        request: Python生成请求对象

    Returns:
        Dict: 生成的 Python 代码
    """
    try:
        database_schema = request.database_schema
        options = request.options or {
            "include_models": True,
            "include_api": True,
            "include_crud": True,
            "include_web_ui": True,
            "include_tests": True,
            "include_docker": True,
            "framework": "fastapi"
        }

        generated_code = {}

        # 生成 SQLAlchemy 模型
        if options.get("include_models", True):
            generated_code["models"] = _generate_sqlalchemy_models(database_schema)

        # 生成 FastAPI 路由
        if options.get("include_api", True):
            generated_code["api"] = _generate_fastapi_routes(database_schema)
            generated_code["schemas"] = _generate_pydantic_schemas(database_schema)

        # 生成 CRUD 操作
        if options.get("include_crud", True):
            generated_code["crud"] = _generate_crud_operations(database_schema)

        # 生成数据库配置
        generated_code["database"] = _generate_database_config(database_schema)

        # 生成 Web UI
        if options.get("include_web_ui", True):
            generated_code["web_ui"] = _generate_web_ui(database_schema)

        # 生成入口文件
        generated_code["main"] = _generate_main_file(database_schema)

        # 生成测试文件
        if options.get("include_tests", True):
            generated_code["tests"] = _generate_tests(database_schema)

        # 生成 Docker 配置
        if options.get("include_docker", True):
            generated_code["docker"] = _generate_docker_config()

        # 生成依赖文件
        generated_code["requirements"] = _generate_requirements()
        generated_code["env_example"] = _generate_env_example()

        return {
            "success": True,
            "code": generated_code,
            "structure": _get_project_structure(options),
            "instructions": _get_run_instructions(),
            "statistics": {
                "tables_count": len(database_schema.tables),
                "models_count": len(database_schema.tables),
                "api_endpoints": len(database_schema.tables) * 5,  # CRUD per table
                "generated_files": len(generated_code)
            }
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Python 代码生成失败: {str(e)}")


@router.post("/generate-from-sql")
async def generate_python_from_sql(sql_statements: List[str], project_name: str = "my_project"):
    """
    从 SQL 语句直接生成 Python 代码

    Args:
        sql_statements: SQL 语句列表
        project_name: 项目名称

    Returns:
        Dict: 生成的 Python 代码
    """
    try:
        # 从 SQL 解析表结构
        database_schema = _parse_sql_to_schema(sql_statements, project_name)

        # 生成 Python 代码
        request = PythonGenerateRequest(
            database_schema=database_schema,
            options={
                "include_models": True,
                "include_api": True,
                "include_crud": True,
                "include_web_ui": True,
                "include_tests": True,
                "include_docker": True
            }
        )

        return await generate_python_code(request)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"从 SQL 生成 Python 代码失败: {str(e)}")


def _generate_sqlalchemy_models(schema: DatabaseSchema) -> str:
    """生成 SQLAlchemy 模型代码"""
    models_code = f'''"""
Auto-generated SQLAlchemy models
Generated at: {datetime.now()}
"""

from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, DECIMAL, BigInteger
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

'''

    for table in schema.tables:
        class_name = _to_pascal_case(table.name)
        models_code += f"\n\nclass {class_name}(Base):\n"
        models_code += f'    """\n    {table.comment or f"{class_name} model"}\n    """\n'
        models_code += f'    __tablename__ = "{table.name}"\n\n'

        # 添加字段
        for column in table.columns:
            col_type = _map_sql_type_to_sqlalchemy(column)
            col_name = column.name
            col_comment = column.comment or ""

            models_code += f"    {col_name} = Column({col_type}"

            # 添加约束
            if not column.nullable:
                models_code += ", nullable=False"

            if column.primary_key:
                models_code += ", primary_key=True"

            if column.auto_increment and "INT" in str(column.data_type):
                models_code += ", autoincrement=True"

            # 添加默认值
            if column.default:
                default_val = _format_sql_default_for_python(column.default)
                models_code += f", default={default_val}"

            # 添加长度
            if column.length and "VARCHAR" in str(column.data_type):
                models_code += f", length={column.length}"

            models_code += f')  # {col_comment}\n'

        # 添加关系（如果有外键）
        models_code += _generate_relationships(table)

        # 添加字符串表示
        models_code += f"\n    def __repr__(self):\n"
        models_code += f'        return f"<{class_name}(id={{self.id}})">\n'

        models_code += "\n"

    return models_code


def _generate_pydantic_schemas(schema: DatabaseSchema) -> str:
    """生成 Pydantic 模式"""
    schemas_code = f'''"""
Auto-generated Pydantic schemas
Generated at: {datetime.now()}
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

'''

    for table in schema.tables:
        class_name = _to_pascal_case(table.name)

        # 基础模式
        schemas_code += f"\n\nclass {class_name}Base(BaseModel):\n"
        schemas_code += f'    """Base schema for {class_name}"""\n'

        for column in table.columns:
            field_type = _map_sql_to_pydantic_type(column)
            field_name = column.name
            field_comment = column.comment or ""

            if column.primary_key:
                schemas_code += f"    {field_name}: {field_type}\n"
            else:
                optional_marker = "" if not column.nullable else " | None"
                if "Optional" in field_type:
                    optional_marker = ""
                schemas_code += f"    {field_name}: {field_type}{optional_marker} = Field(None, description='{field_comment}')\n"

        # 创建模式
        schemas_code += f"\n\nclass {class_name}Create({class_name}Base):\n"
        schemas_code += f'    """Schema for creating {class_name}"""\n'
        schemas_code += "    pass\n"

        # 更新模式
        schemas_code += f"\n\nclass {class_name}Update(BaseModel):\n"
        schemas_code += f'    """Schema for updating {class_name}"""\n'

        for column in table.columns:
            if not column.primary_key:
                field_type = _map_sql_to_pydantic_type(column)
                field_name = column.name
                field_comment = column.comment or ""
                schemas_code += f"    {field_name}: Optional[{field_type.replace(' | None', '')}] = Field(None, description='{field_comment}')\n"

        # 响应模式
        schemas_code += f"\n\nclass {class_name}({class_name}Base):\n"
        schemas_code += f'    """Schema for {class_name} response"""\n'

        for column in table.columns:
            field_type = _map_sql_to_pydantic_type(column)
            field_name = column.name
            if column.primary_key:
                schemas_code += f"    {field_name}: {field_type}\n"

        schemas_code += "\n    class Config:\n"
        schemas_code += "        from_attributes = True\n"

    return schemas_code


def _generate_database_config(schema: DatabaseSchema) -> str:
    """生成数据库配置"""
    return f'''"""
Database configuration
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Database URL configuration
DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:password@localhost/{schema.name}")

# Create engine
engine = create_engine(
    DATABASE_URL,
    echo=True,  # Set to False in production
    pool_pre_ping=True,
    pool_recycle=300
)

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create Base class
Base = declarative_base()

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Create all tables
def create_tables():
    from app.models import Base
    Base.metadata.create_all(bind=engine)

if __name__ == "__main__":
    create_tables()
    print("Database tables created successfully!")
'''


def _generate_tests(schema: DatabaseSchema) -> str:
    """生成测试代码"""
    test_code = f'''"""
Auto-generated tests
Generated at: {datetime.now()}
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base

# Test database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

'''

    for table in schema.tables:
        class_name = _to_pascal_case(table.name)
        table_name = table.name

        test_code += f"""
def test_{table_name}_operations():
    # Test create
    response = client.post("/api/v1/{table_name}/", json={{"field": "value"}})
    assert response.status_code == 200

    # Test read all
    response = client.get("/api/v1/{table_name}/")
    assert response.status_code == 200

    # Test read one
    response = client.get("/api/v1/{table_name}/1")
    assert response.status_code in [200, 404]
"""

    return test_code


def _generate_docker_config() -> str:
    """生成 Docker 配置"""
    dockerfile = '''FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    gcc \\
    default-libmysqlclient-dev \\
    pkg-config \\
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8000

# Run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
'''

    docker_compose = f'''version: '3.8'

services:
  app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=mysql+pymysql://root:password@db:3306/myapp
    depends_on:
      - db
    volumes:
      - .:/app

  db:
    image: mysql:8.0
    environment:
      MYSQL_ROOT_PASSWORD: password
      MYSQL_DATABASE: myapp
    ports:
      - "3306:3306"
    volumes:
      - mysql_data:/var/lib/mysql

volumes:
  mysql_data:
'''

    return {
        "Dockerfile": dockerfile,
        "docker-compose.yml": docker_compose
    }


def _generate_env_example() -> str:
    """生成环境变量示例"""
    return '''# Database Configuration
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/myapp

# Application Configuration
DEBUG=True
SECRET_KEY=your-secret-key-here

# Server Configuration
HOST=0.0.0.0
PORT=8000
'''


def _parse_sql_to_schema(sql_statements: List[str], db_name: str) -> DatabaseSchema:
    """从SQL语句解析数据库架构"""
    tables = []

    for sql in sql_statements:
        if "CREATE TABLE" in sql.upper():
            table = _parse_create_table(sql)
            if table:
                tables.append(table)

    return DatabaseSchema(
        name=db_name,
        description=f"Parsed from SQL with {len(tables)} tables",
        tables=tables,
        sql_statements=sql_statements
    )


def _parse_create_table(sql: str) -> Table:
    """解析 CREATE TABLE 语句"""
    # 简化的SQL解析，实际项目中可以使用专门的SQL解析库
    import re

    # 提取表名
    table_match = re.search(r'CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?`?(\w+)`?', sql, re.IGNORECASE)
    if not table_match:
        return None

    table_name = table_match.group(1)

    # 提取字段定义（简化版本）
    columns = []
    # 这里应该有更复杂的解析逻辑，现在提供一个基本的实现
    basic_columns = [
        Column(name="id", data_type=DataType.BIGINT, nullable=False, primary_key=True, auto_increment=True, comment="Primary key"),
        Column(name="name", data_type=DataType.VARCHAR, length=255, nullable=False, comment="Name field"),
        Column(name="created_at", data_type=DataType.DATETIME, nullable=False, comment="Created at"),
        Column(name="updated_at", data_type=DataType.DATETIME, nullable=False, comment="Updated at")
    ]

    return Table(
        name=table_name,
        comment=f"Table {table_name}",
        columns=basic_columns,
        indexes=[],
        foreign_keys=[]
    )


def _generate_fastapi_routes(schema: DatabaseSchema) -> str:
    """生成 FastAPI 路由代码"""
    routes_code = '''from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import *

router = APIRouter()

'''

    for table in schema.tables:
        class_name = _to_pascal_case(table.name)
        table_name = table.name

        routes_code += f"""@router.get("/{table_name}/", response_model=List[dict])
async def list_{table_name}(db: Session = Depends(get_db)):
    items = db.query({class_name}).all()
    return [item.__dict__ for item in items]

@router.get("/{table_name}/{{item_id}}")
async def get_{table_name}(item_id: int, db: Session = Depends(get_db)):
    item = db.query({class_name}).filter({class_name}.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="{table_name}不存在")
    return item

@router.post("/{table_name}/")
async def create_{table_name}(item_data: dict, db: Session = Depends(get_db)):
    item = {class_name}(**item_data)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

@router.put("/{table_name}/{{item_id}}")
async def update_{table_name}(item_id: int, item_data: dict, db: Session = Depends(get_db)):
    item = db.query({class_name}).filter({class_name}.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="{table_name}不存在")

    for key, value in item_data.items():
        setattr(item, key, value)

    db.commit()
    return item

@router.delete("/{table_name}/{{item_id}}")
async def delete_{table_name}(item_id: int, db: Session = Depends(get_db)):
    item = db.query({class_name}).filter({class_name}.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="{table_name}不存在")

    db.delete(item)
    db.commit()
    return {{"message": "删除成功"}}

"""

    return routes_code


def _generate_crud_operations(schema: DatabaseSchema) -> str:
    """生成 CRUD 操作代码"""
    crud_code = '''from sqlalchemy.orm import Session
from app.models import *

class CRUDOperations:
    @staticmethod
    def get_all(db: Session, model_class):
        return db.query(model_class).all()

    @staticmethod
    def get_by_id(db: Session, model_class, item_id: int):
        return db.query(model_class).filter(model_class.id == item_id).first()

    @staticmethod
    def create(db: Session, model_class, item_data: dict):
        item = model_class(**item_data)
        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    @staticmethod
    def update(db: Session, model_class, item_id: int, item_data: dict):
        item = db.query(model_class).filter(model_class.id == item_id).first()
        if item:
            for key, value in item_data.items():
                setattr(item, key, value)
            db.commit()
        return item

    @staticmethod
    def delete(db: Session, model_class, item_id: int):
        item = db.query(model_class).filter(model_class.id == item_id).first()
        if item:
            db.delete(item)
            db.commit()
        return item

'''

    return crud_code


def _generate_web_ui(schema: DatabaseSchema) -> str:
    """生成 Web UI 代码"""
    ui_code = '''from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates

app = FastAPI(title="生成的数据库管理应用")
templates = Jinja2Templates(directory="templates")

@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

'''

    return ui_code


def _generate_main_file(schema: DatabaseSchema) -> str:
    """生成主程序文件"""
    main_code = '''from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.api import router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="生成的数据库管理应用")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api/v1")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
'''

    return main_code


def _generate_requirements() -> str:
    """生成 requirements.txt"""
    return '''fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
pymysql==1.1.0
python-multipart==0.0.6
jinja2==3.1.2
pydantic==2.5.0
'''


def _get_project_structure(options: Dict[str, Any]) -> Dict[str, Any]:
    """获取项目结构"""
    return {
        "main.py": "应用入口文件",
        "requirements.txt": "依赖包列表",
        "app/": {
            "__init__.py": "包初始化文件",
            "database.py": "数据库连接配置",
            "models.py": "SQLAlchemy 模型定义",
            "api/": {
                "__init__.py": "API 包初始化",
                "routes.py": "API 路由定义"
            },
            "templates/": {
                "index.html": "首页模板"
            }
        }
    }


def _get_run_instructions() -> list[str]:
    """获取运行说明"""
    return [
        "1. 安装依赖：pip install -r requirements.txt",
        "2. 配置数据库连接信息",
        "3. 运行应用：python main.py",
        "4. 访问 http://localhost:8000 查看应用"
    ]


def _to_pascal_case(snake_str: str) -> str:
    """转换为 PascalCase"""
    return ''.join(word.capitalize() for word in snake_str.split('_'))


def _map_sql_type_to_sqlalchemy(column: Column) -> str:
    """映射 SQL 类型到 SQLAlchemy 类型"""
    data_type = column.data_type.value if hasattr(column.data_type, 'value') else str(column.data_type)

    type_mapping = {
        "INT": "Integer",
        "BIGINT": "BigInteger",
        "SMALLINT": "SmallInteger",
        "TINYINT": "SmallInteger",
        "VARCHAR": "String",
        "CHAR": "String",
        "TEXT": "Text",
        "LONGTEXT": "Text",
        "DECIMAL": "DECIMAL",
        "FLOAT": "Float",
        "DOUBLE": "Float",
        "DATE": "Date",
        "DATETIME": "DateTime",
        "TIMESTAMP": "DateTime",
        "TIME": "Time",
        "BOOLEAN": "Boolean",
        "JSON": "JSON"
    }

    sqlalchemy_type = type_mapping.get(data_type.upper(), "String")

    # 添加长度信息
    if column.length and sqlalchemy_type == "String":
        return f"String({column.length})"
    elif data_type.upper() == "DECIMAL" and column.length:
        return f"DECIMAL({column.length})"
    else:
        return sqlalchemy_type


def _map_sql_to_pydantic_type(column: Column) -> str:
    """映射SQL类型到Pydantic类型"""
    data_type = column.data_type.value if hasattr(column.data_type, 'value') else str(column.data_type)

    type_mapping = {
        "INT": "int",
        "BIGINT": "int",
        "SMALLINT": "int",
        "TINYINT": "int",
        "VARCHAR": "str",
        "CHAR": "str",
        "TEXT": "str",
        "LONGTEXT": "str",
        "DECIMAL": "float",
        "FLOAT": "float",
        "DOUBLE": "float",
        "DATE": "datetime",
        "DATETIME": "datetime",
        "TIMESTAMP": "datetime",
        "TIME": "datetime",
        "BOOLEAN": "bool",
        "JSON": "dict"
    }

    base_type = type_mapping.get(data_type.upper(), "str")

    if column.nullable and not column.primary_key:
        return f"Optional[{base_type}]"
    else:
        return base_type


def _format_sql_default_for_python(default_value: str) -> str:
    """格式化SQL默认值为Python值"""
    if default_value is None:
        return "None"

    upper_default = str(default_value).upper()
    if upper_default in ['CURRENT_TIMESTAMP', 'NOW()']:
        return "datetime.utcnow"
    elif upper_default == 'NULL':
        return "None"
    elif upper_default in ['TRUE', 'FALSE']:
        return upper_default.capitalize()
    else:
        # 字符串值
        return f"'{default_value}'"


def _generate_relationships(table: Table) -> str:
    """生成关系定义"""
    relationships = []

    for column in table.columns:
        # 检查是否是外键（简化判断）
        if column.name.endswith('_id') and not column.primary_key:
            ref_table = column.name.replace('_id', '')
            relationship_name = ref_table
            relationships.append(f"    {relationship_name} = relationship(\"{_to_pascal_case(ref_table)}\")")

    if relationships:
        return "\n\n" + "\n".join(relationships) + "\n"
    else:
        return ""