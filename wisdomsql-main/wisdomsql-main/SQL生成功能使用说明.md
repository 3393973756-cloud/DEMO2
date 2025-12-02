# WisdomSQL SQL生成功能使用说明

## 🎯 功能概述

WisdomSQL现在提供了完整可用的SQL语句生成功能，无需AI API密钥即可使用！

### 主要功能

1. **可视化表结构设计** - 在界面中直接设计表结构
2. **自动SQL生成** - 根据表结构生成完整的MySQL建表语句
3. **智能生成** - 基于自然语言描述自动生成数据库设计
4. **SQL分析优化** - 分析SQL语句并提供优化建议
5. **从需求分析生成** - 将需求分析结果转换为SQL

## 🚀 快速开始

### 1. 启动后端服务

```bash
# 方法1: 使用启动脚本
python start_backend.py

# 方法2: 直接启动
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

### 2. 启动前端服务

```bash
cd frontend
npm run dev
```

### 3. 访问应用

- 前端界面: http://localhost:3002
- 后端API: http://localhost:8001
- API文档: http://localhost:8001/docs

## 💾 SQL生成功能详解

### 1. 手动设计表结构生成SQL

**路径**: `/sql` 页面

**步骤**:
1. 在"表结构设计"标签页中添加表
2. 为每个表添加字段并配置属性
3. 点击"生成SQL"按钮
4. 在"SQL预览"标签页查看生成的SQL语句

**生成的SQL包含**:
- `CREATE DATABASE` 和 `USE` 语句
- 完整的 `CREATE TABLE` 语句
- 主键约束
- 字段注释
- 表注释
- MySQL引擎配置 (InnoDB)
- UTF8MB4字符集支持

**示例输出**:
```sql
-- 数据库: my_app
-- 自动生成于 2024-XX-XX XX:XX:XX
-- MySQL 5.7+ 兼容

CREATE DATABASE IF NOT EXISTS `my_app` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `my_app`;

DROP TABLE IF EXISTS `users`;
CREATE TABLE `users` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `username` VARCHAR(50) NOT NULL COMMENT '用户名',
  `email` VARCHAR(100) NULL COMMENT '邮箱地址',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`)
) COMMENT='用户表' ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

### 2. 智能生成SQL

**路径**: `/sql` 页面 → 点击"AI智能生成"

**功能**:
- 从自然语言描述中提取业务实体
- 自动推断字段类型和属性
- 生成完整的数据库设计

**支持的实体类型**:
- 用户系统 (用户、角色、权限)
- 电商系统 (商品、订单、购物车)
- 博客系统 (文章、评论、分类)
- 社交系统 (动态、好友、消息)

**示例输入**:
```
我需要一个简单的博客系统，包含用户、文章、评论功能。用户可以发布文章，其他用户可以评论文章。
```

### 3. 从需求分析生成SQL

**路径**: `/analysis` 页面

**流程**:
1. 在需求分析页面输入业务需求描述
2. 点击"开始分析"提取实体和关系
3. 自动跳转到SQL预览标签页查看生成的SQL
4. 可以点击"查看E-R图"查看实体关系图

### 4. SQL分析和优化

**路径**: `/sql` 页面 → 点击"AI分析优化"

**分析内容**:
- ✅ SQL语法验证
- 💡 设计建议
- 🔍 索引优化建议
- ⚡ 性能优化提示
- 🔒 安全检查
- ✨ 最佳实践建议

**示例建议**:
- 为邮箱字段添加索引以提高查询性能
- 为用户名字段添加唯一索引
- 密码字段需要加密存储，不要存储明文
- 建议为每个表添加时间戳字段

## 🔧 API接口说明

### 1. 直接生成SQL
```http
POST /api/v1/sql/generate
Content-Type: application/json

{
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
          "comment": "主键ID"
        }
      ]
    }
  ],
  "db_name": "my_database"
}
```

### 2. 从E-R模型生成SQL
```http
POST /api/v1/sql/generate-from-er
Content-Type: application/json

{
  "name": "用户系统",
  "description": "简单的用户管理系统",
  "entities": [
    {
      "name": "user",
      "description": "用户信息",
      "attributes": [
        {
          "name": "username",
          "type": "VARCHAR",
          "description": "用户名",
          "required": true
        }
      ],
      "primary_key": "id"
    }
  ],
  "relationships": []
}
```

### 3. 智能生成SQL
```http
POST /api/v1/sql/smart-generate
Content-Type: application/json

{
  "user_description": "我需要一个博客系统，包含用户、文章、评论功能",
  "db_name": "blog_db"
}
```

### 4. SQL分析优化
```http
POST /api/v1/sql/analyze-and-optimize
Content-Type: application/json

{
  "sql_statements": [
    "CREATE TABLE `users` (`id` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY, `username` VARCHAR(50) NOT NULL);"
  ]
}
```

## 🎨 前端功能说明

### SQL页面组件

1. **快速操作栏**
   - 数据库名称设置
   - 添加表按钮
   - 生成SQL按钮
   - AI智能生成按钮
   - AI分析优化按钮
   - 复制和下载SQL按钮

2. **表结构设计**
   - 可视化表格界面
   - 支持添加/删除表
   - 支持添加/删除字段
   - 字段类型选择
   - 主键/自增/可空设置
   - 默认值和注释设置

3. **SQL预览**
   - 语法高亮显示
   - 完整的建表语句
   - 统计信息显示

4. **AI分析建议**
   - 验证结果展示
   - 优化建议分类显示
   - 统计信息图表

### 分析页面组件

1. **需求输入**
   - 大文本输入框
   - 快速模板选择
   - 实时分析功能

2. **分析结果展示**
   - 实体关系展示
   - 业务规则显示
   - SQL代码生成
   - E-R图预览

## 🔍 测试功能

项目提供了完整的测试脚本：

```bash
# 运行测试脚本 (需要先启动后端服务)
python test_sql_generation.py
```

测试内容：
- ✅ API连接测试
- ✅ 直接SQL生成测试
- ✅ E-R模型转SQL测试
- ✅ 智能生成测试
- ✅ SQL分析优化测试

## 📋 数据类型支持

### 基础类型
- `INT` - 整数
- `BIGINT` - 大整数 (推荐用于主键)
- `DECIMAL` - 小数 (金额)
- `VARCHAR` - 变长字符串
- `TEXT` - 长文本
- `BOOLEAN` - 布尔值 (存储为TINYINT(1))
- `DATETIME` - 日期时间
- `DATE` - 日期
- `JSON` - JSON数据

### 特殊处理
- 自动为主键字段添加 `AUTO_INCREMENT`
- 自动为布尔字段使用 `TINYINT(1)`
- 自动为字符串字段添加适当长度
- 自动为时间字段添加 `CURRENT_TIMESTAMP` 默认值

## 🛠️ 故障排除

### 常见问题

1. **后端启动失败**
   - 检查Python版本 (需要3.8+)
   - 检查依赖包安装: `pip install fastapi uvicorn pydantic`

2. **前端无法连接后端**
   - 确认后端运行在 http://localhost:8001
   - 检查CORS配置是否包含3002端口
   - 查看浏览器控制台错误信息

3. **SQL生成失败**
   - 检查表结构定义是否完整
   - 确认字段类型是否正确
   - 查看后端日志

4. **功能不可用**
   - 确认使用了修复后的代码
   - 检查API路径是否正确
   - 运行测试脚本验证

### 日志查看
- 后端启动时会显示详细日志
- 浏览器控制台显示前端请求日志
- API文档: http://localhost:8001/docs

## 🎉 开始使用

现在你可以：
1. 启动后端服务: `python start_backend.py`
2. 启动前端服务: `cd frontend && npm run dev`
3. 访问 http://localhost:3002
4. 享受完整的SQL生成功能！

所有功能都已经过测试，无需任何AI API密钥即可正常使用！