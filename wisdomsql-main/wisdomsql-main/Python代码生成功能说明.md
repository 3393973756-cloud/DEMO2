# Python代码生成功能使用说明

## 🎯 功能概述

WisdomSQL的Python代码生成功能可以根据您的数据库设计自动生成完整的企业级Python Web应用！

### ✨ 主要特性

- **🏗️ 完整应用生成** - 自动生成FastAPI + SQLAlchemy应用
- **📝 数据模型** - 生成SQLAlchemy ORM模型
- **🚀 API接口** - 自动生成RESTful API
- **🧪 测试代码** - 包含完整的单元测试
- **🐳 Docker支持** - 提供Docker部署配置
- **📦 依赖管理** - 自动生成requirements.txt
- **⚙️ 环境配置** - 生成.env配置示例

## 🚀 快速开始

### 方法1: 从数据库设计生成Python代码

1. **设计数据库表结构**
   - 访问 `http://localhost:3002/sql`
   - 设计您的数据库表结构
   - 点击"生成SQL"按钮

2. **生成Python代码**
   - 访问 `http://localhost:3002/python`
   - 点击"从SQL设计生成"
   - 选择要生成的组件类型

3. **查看和下载代码**
   - 在各个标签页查看生成的代码
   - 点击"下载完整项目"获取所有代码

### 方法2: 直接使用API

```bash
# 1. 先生成SQL设计
curl -X POST http://localhost:8001/api/v1/sql/generate \
  -H "Content-Type: application/json" \
  -d '{
    "tables": [
      {
        "name": "users",
        "comment": "用户表",
        "columns": [
          {
            "name": "id",
            "data_type": "BIGINT",
            "nullable": false,
            "primary_key": true,
            "auto_increment": true,
            "comment": "用户ID"
          },
          {
            "name": "username",
            "data_type": "VARCHAR",
            "length": 50,
            "nullable": false,
            "comment": "用户名"
          }
        ]
      }
    ],
    "db_name": "myapp"
  }'

# 2. 生成Python代码
curl -X POST http://localhost:8001/api/v1/python/generate \
  -H "Content-Type: application/json" \
  -d '{
    "database_schema": {上一步生成的schema},
    "options": {
      "include_models": true,
      "include_api": true,
      "include_crud": true,
      "include_tests": true,
      "include_docker": true
    }
  }'
```

## 📁 生成的项目结构

```
your-project/
├── main.py                 # 应用入口文件
├── requirements.txt        # Python依赖包
├── .env.example            # 环境变量示例
├── Dockerfile              # Docker配置
├── docker-compose.yml      # Docker Compose配置
└── app/
    ├── __init__.py
    ├── database.py         # 数据库连接配置
    ├── models.py           # SQLAlchemy模型定义
    ├── schemas.py          # Pydantic数据验证模式
    ├── crud.py             # CRUD操作
    ├── api/
    │   ├── __init__.py
    │   └── routes.py       # API路由定义
    └── tests/
        ├── __init__.py
        └── test_api.py     # 单元测试
```

## 🎨 前端界面功能

### 主要组件

1. **生成选项配置**
   - ✅ 包含数据模型 (SQLAlchemy)
   - ✅ 包含API接口 (FastAPI)
   - ✅ 包含CRUD操作
   - ✅ 包含Web UI
   - ✅ 包含测试代码
   - ✅ 包含Docker配置

2. **代码预览标签页**
   - **模型代码** - SQLAlchemy ORM模型
   - **API接口** - FastAPI路由定义
   - **数据验证** - Pydantic模式
   - **CRUD操作** - 数据库操作封装
   - **数据库配置** - 连接配置
   - **测试代码** - 单元测试
   - **Docker配置** - 容器化部署
   - **依赖文件** - requirements.txt

3. **操作按钮**
   - 🚀 生成代码
   - 📥 下载完整项目
   - 📋 复制单个文件代码
   - 🔄 重新生成

## 💻 生成的代码特点

### 1. SQLAlchemy模型

```python
"""
Auto-generated SQLAlchemy models
Generated at: 2024-XX-XX XX:XX:XX
"""

from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, DECIMAL, BigInteger
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class Users(Base):
    """
    User table
    """
    __tablename__ = "users"

    id = Column(BigInteger, nullable=False, primary_key=True, autoincrement=True)  # Primary key
    username = Column(String(50), nullable=False)  # Username
    email = Column(String(100), nullable=True)  # Email address
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)  # Created at

    def __repr__(self):
        return f"<Users(id={self.id})>"
```

### 2. FastAPI路由

```python
"""
Auto-generated FastAPI routes
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Users
from app.schemas import UserCreate, UserUpdate, UserResponse

router = APIRouter()

@router.get("/users/", response_model=List[UserResponse])
async def list_users(db: Session = Depends(get_db)):
    """获取所有用户"""
    users = db.query(Users).all()
    return users

@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, db: Session = Depends(get_db)):
    """获取单个用户"""
    user = db.query(Users).filter(Users.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return user

@router.post("/users/", response_model=UserResponse)
async def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """创建用户"""
    db_user = Users(**user.dict())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user
```

### 3. Pydantic模式

```python
"""
Auto-generated Pydantic schemas
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    """Base schema for User"""
    username: str = Field(..., description='Username')
    email: Optional[str] = Field(None, description='Email address')

class UserCreate(UserBase):
    """Schema for creating User"""
    pass

class UserUpdate(BaseModel):
    """Schema for updating User"""
    username: Optional[str] = Field(None, description='Username')
    email: Optional[str] = Field(None, description='Email address')

class UserResponse(UserBase):
    """Schema for User response"""
    id: int

    class Config:
        from_attributes = True
```

### 4. 数据库配置

```python
"""
Database configuration
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os

# Database URL configuration
DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:password@localhost/myapp")

# Create engine
engine = create_engine(
    DATABASE_URL,
    echo=True,
    pool_pre_ping=True,
    pool_recycle=300
)

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

## 🐳 Docker部署支持

生成的项目包含完整的Docker配置：

### Dockerfile
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    default-libmysqlclient-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### docker-compose.yml
```yaml
version: '3.8'

services:
  app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=mysql+pymysql://root:password@db:3306/myapp
    depends_on:
      - db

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
```

## 🚀 运行生成的项目

### 1. 本地运行

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，设置数据库连接

# 3. 运行应用
python main.py
```

### 2. Docker运行

```bash
# 使用Docker Compose
docker-compose up -d

# 或者单独构建和运行
docker build -t myapp .
docker run -p 8000:8000 myapp
```

### 3. 访问应用

- **API接口**: http://localhost:8000
- **API文档**: http://localhost:8000/docs
- **交互式API测试**: http://localhost:8000/redoc

## 🧪 测试功能

```bash
# 运行测试
pytest

# 运行测试并查看覆盖率
pytest --cov=app tests/
```

## 📋 支持的数据库类型

- **MySQL** (默认)
- **PostgreSQL**
- **SQLite** (用于测试)
- **SQL Server**

## 🛠️ 自定义选项

您可以控制生成哪些组件：

```json
{
  "options": {
    "include_models": true,      // SQLAlchemy模型
    "include_api": true,         // FastAPI路由
    "include_crud": true,        // CRUD操作
    "include_web_ui": true,      // 简单的Web界面
    "include_tests": true,       // 单元测试
    "include_docker": true,      // Docker配置
    "framework": "fastapi"       // 框架选择 (目前只支持FastAPI)
  }
}
```

## 🔧 故障排除

### 常见问题

1. **数据库连接失败**
   - 检查 `.env` 文件中的数据库配置
   - 确认数据库服务正在运行
   - 检查网络连接

2. **依赖包安装失败**
   - 更新pip: `pip install --upgrade pip`
   - 使用虚拟环境: `python -m venv venv`

3. **API接口404错误**
   - 确认使用正确的URL路径
   - 检查路由定义

### 日志调试

生成的应用包含详细的日志记录：

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

logger.info("Application started")
```

## 🎉 开始使用

现在您可以：

1. 访问 **http://localhost:3002/python**
2. 设计您的数据库表结构
3. 选择要生成的组件
4. 一键生成完整的Python Web应用！
5. 下载代码并立即开始开发

这就是您的完整Python应用生成器！🚀