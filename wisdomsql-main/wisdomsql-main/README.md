# 🧠 WisdomSQL - 智能数据库设计助手

> 🚀 基于 AI 的自动化数据库设计与应用原型生成平台

## 📖 项目简介

WisdomSQL 是一个智能化的数据库设计助手，能够：

- 🎯 **用户需求分析**：自动解析自然语言需求，提取数据需求和功能需求
- 📊 **E-R 模型生成**：自动生成实体关系模型和 Mermaid 可视化图表
- 💾 **SQL 语句生成**：生成可直接执行的 MySQL 8.0 建表语句
- 🔄 **业务流程分析**：分析业务流程，生成流程型 E-R 模型
- 🐍 **Python 代码生成**：自动生成完整的应用原型代码
- 💡 **对话式修改**：支持用户追加修改需求

## 🏗️ 项目架构

```
wisdomsql/
├── backend/                 # 后端服务 (Python FastAPI)
│   ├── app/
│   │   ├── agents/         # AI 智能体模块
│   │   ├── api/           # API 路由
│   │   ├── core/          # 核心配置
│   │   ├── models/        # 数据模型
│   │   └── services/      # 业务逻辑
│   ├── requirements.txt
│   └── main.py
├── frontend/               # 前端服务 (React + TypeScript)
│   ├── src/
│   │   ├── components/    # React 组件
│   │   ├── pages/         # 页面组件
│   │   ├── services/      # API 服务
│   │   └── utils/         # 工具函数
│   ├── package.json
│   └── vite.config.ts
├── database/               # 数据库脚本
├── docs/                   # 文档
└── README.md
```

## 🎯 核心功能

### 1. 智能需求分析
- 实体识别与关系抽取
- 数据类型自动推断
- 业务规则提取
- 约束条件分析

### 2. E-R 模型生成
- 自动化实体关系建模
- Mermaid 图表生成
- 规范化检查
- 可视化编辑

### 3. SQL 代码生成
- MySQL 8.0 兼容
- 完整 DDL 语句
- 性能优化建议
- 索引与约束

### 4. Python 应用生成
- SQLAlchemy ORM
- FastAPI REST 接口
- 数据库操作脚本
- Web 界面原型

## 🚀 快速开始

### 后端服务
```bash
cd wisdomsql/backend
pip install -r requirements.txt
python main.py
```

### 前端服务
```bash
cd wisdomsql/frontend
npm install
npm run dev
```

## 📚 技术栈

- **后端**: Python, FastAPI, SQLAlchemy, Pydantic
- **前端**: React, TypeScript, Ant Design, Vite
- **数据库**: MySQL 8.0
- **AI**: OpenAI GPT, Claude API
- **可视化**: Mermaid, ReactFlow

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License