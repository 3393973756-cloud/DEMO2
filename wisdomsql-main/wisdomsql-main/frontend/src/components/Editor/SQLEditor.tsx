import React, { useState, useRef, useEffect } from 'react';
import { Card, Button, Space, Typography, Alert, Tabs, Row, Col, Spin, Empty, message, Switch } from 'antd';
import { PlayCircleOutlined, ClearOutlined, CopyOutlined, DownloadOutlined, UploadOutlined, EyeOutlined, EditOutlined } from '@ant-design/icons';
import ERDiagram from '../Visualization/ERDiagram';
import './SQLEditor.css';

const { Title, Paragraph, Text } = Typography;
const { TabPane } = Tabs;

interface SQLResult {
  success: boolean;
  message: string;
  data?: any;
  errors?: string[];
}

interface TableInfo {
  name: string;
  comment?: string;
  columns: Array<{
    name: string;
    data_type: string;
    nullable: boolean;
    primary_key: boolean;
    auto_increment?: boolean;
    default?: string;
    comment?: string;
  }>;
  foreign_keys?: Array<{
    column_name: string;
    reference_table: string;
    reference_column: string;
    on_delete?: string;
  }>;
}

interface ERData {
  success: boolean;
  message: string;
  nodes: Array<{
    id: string;
    category: string;
    name: string;
    x: number;
    y: number;
    color?: string;
    shape?: string;
    isPrimaryKey?: boolean;
  }>;
  links: Array<{
    source: string;
    target: string;
    type: string;
    label?: string;
  }>;
  tables?: TableInfo[];
}

const SQLEditor: React.FC = () => {
  const [sqlInput, setSqlInput] = useState<string>(`-- 示例 SQL 建表语句
CREATE TABLE users (
  id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '用户ID',
  username VARCHAR(50) NOT NULL COMMENT '用户名',
  email VARCHAR(100) COMMENT '邮箱',
  phone VARCHAR(20) COMMENT '电话',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
);

CREATE TABLE orders (
  id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '订单ID',
  user_id BIGINT COMMENT '用户ID',
  order_number VARCHAR(50) NOT NULL COMMENT '订单号',
  total_amount DECIMAL(10,2) COMMENT '总金额',
  status VARCHAR(20) DEFAULT 'pending' COMMENT '订单状态',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE products (
  id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '产品ID',
  name VARCHAR(200) NOT NULL COMMENT '产品名称',
  description TEXT COMMENT '产品描述',
  price DECIMAL(10,2) COMMENT '价格',
  stock_quantity INT DEFAULT 0 COMMENT '库存数量'
);`);
  const [loading, setLoading] = useState<boolean>(false);
  const [erData, setErData] = useState<ERData | null>(null);
  const [activeTab, setActiveTab] = useState<string>('1');
  const [error, setError] = useState<string | null>(null);

  // 示例 SQL 模板
  const sqlTemplates = [
    {
      name: '用户管理系统',
      sql: `CREATE TABLE users (
  id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '用户ID',
  username VARCHAR(50) NOT NULL COMMENT '用户名',
  email VARCHAR(100) UNIQUE NOT NULL COMMENT '邮箱',
  password_hash VARCHAR(255) NOT NULL COMMENT '密码哈希',
  avatar_url VARCHAR(500) COMMENT '头像URL',
  phone VARCHAR(20) COMMENT '电话',
  is_active BOOLEAN DEFAULT TRUE COMMENT '是否激活',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
);

CREATE TABLE user_profiles (
  id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '配置ID',
  user_id BIGINT NOT NULL COMMENT '用户ID',
  first_name VARCHAR(50) COMMENT '名',
  last_name VARCHAR(50) COMMENT '姓',
  bio TEXT COMMENT '个人简介',
  date_of_birth DATE COMMENT '出生日期',
  address TEXT COMMENT '地址',
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);`
    },
    {
      name: '电商系统',
      sql: `CREATE TABLE customers (
  id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '客户ID',
  name VARCHAR(100) NOT NULL COMMENT '客户姓名',
  email VARCHAR(100) UNIQUE NOT NULL COMMENT '邮箱',
  phone VARCHAR(20) COMMENT '电话',
  address TEXT COMMENT '地址',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间'
);

CREATE TABLE categories (
  id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '分类ID',
  name VARCHAR(100) NOT NULL COMMENT '分类名称',
  description TEXT COMMENT '分类描述',
  parent_id BIGINT COMMENT '父分类ID',
  FOREIGN KEY (parent_id) REFERENCES categories(id)
);

CREATE TABLE products (
  id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '产品ID',
  name VARCHAR(200) NOT NULL COMMENT '产品名称',
  description TEXT COMMENT '产品描述',
  price DECIMAL(10,2) NOT NULL COMMENT '价格',
  stock_quantity INT DEFAULT 0 COMMENT '库存数量',
  category_id BIGINT COMMENT '分类ID',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  FOREIGN KEY (category_id) REFERENCES categories(id)
);`
    }
  ];

  // 解析 SQL 为 E-R 图
  const parseSQL = async () => {
    if (!sqlInput.trim()) {
      message.error('请输入 SQL 语句');
      return;
    }

    setLoading(true);
    setError(null);
    setErData(null);

    try {
      const response = await fetch('/api/v1/er-parser/parse-sql', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          sql: sqlInput.trim(),
          layout_algorithm: 'force-directed',
          optimize_layout: true
        })
      });

      const result: ERData = await response.json();

      if (result.success) {
        setErData(result);
        setActiveTab('2'); // 切换到 E-R 图标签页
        message.success(`成功生成 E-R 图，共 ${result.nodes.length} 个节点，${result.links.length} 个关系`);
      } else {
        setError(result.message);
        if (result.errors && result.errors.length > 0) {
          setError(result.message + '\\n\\n错误详情：\\n' + result.errors.join('\\n'));
        }
        message.error('SQL 解析失败');
      }
    } catch (error) {
      const errorMsg = `网络错误或服务器异常: ${error}`;
      setError(errorMsg);
      message.error(errorMsg);
    } finally {
      setLoading(false);
    }
  };

  // 清空编辑器
  const clearEditor = () => {
    setSqlInput('');
    setErData(null);
    setError(null);
    setActiveTab('1');
  };

  // 复制 SQL
  const copySQL = () => {
    navigator.clipboard.writeText(sqlInput);
    message.success('SQL 已复制到剪贴板');
  };

  // 使用模板
  const useTemplate = (template: { name: string; sql: string }) => {
    setSqlInput(template.sql);
    message.success(`已加载模板: ${template.name}`);
  };

  // 渲染 E-R 图预览
  const renderERPreview = () => {
    if (!erData) {
      return <Empty description="暂无 E-R 图数据，请先输入 SQL 并解析" />;
    }

    const { nodes, links } = erData;

    return (
      <div className="er-preview">
        <div className="er-stats">
          <Space size="large">
            <Text>节点数量: <strong>{nodes.length}</strong></Text>
            <Text>关系数量: <strong>{links.length}</strong></Text>
            <Space>
              <Text>视图模式:</Text>
              <Switch
                checkedChildren={<EyeOutlined />}
                unCheckedChildren={<EditOutlined />}
                defaultChecked
              />
            </Space>
          </Space>
        </div>

        <div className="er-content">
          <ERDiagram
            data={erData}
            width={800}
            height={500}
            interactive={true}
          />
        </div>
      </div>
    );
  };

  return (
    <div className="sql-editor">
      <Card>
        <div className="editor-header">
          <Title level={3}>
            <span className="title-icon">📝</span>
            SQL 编辑器
          </Title>
          <Paragraph type="secondary">
            输入 SQL 建表语句，系统将自动解析并生成 E-R 图
          </Paragraph>
        </div>

        {/* 模板选择 */}
        <div className="template-section">
          <Title level={5}>快速开始模板</Title>
          <Space wrap>
            {sqlTemplates.map((template, index) => (
              <Button
                key={index}
                onClick={() => useTemplate(template)}
                type="default"
                size="small"
              >
                {template.name}
              </Button>
            ))}
          </Space>
        </div>

        <Tabs activeKey={activeTab} onChange={setActiveTab}>
          <TabPane tab="SQL 编辑器" key="1">
            <div className="sql-input-section">
              <div className="editor-toolbar">
                <Space>
                  <Button
                    type="primary"
                    icon={<PlayCircleOutlined />}
                    onClick={parseSQL}
                    loading={loading}
                  >
                    生成 E-R 图
                  </Button>
                  <Button
                    icon={<ClearOutlined />}
                    onClick={clearEditor}
                    disabled={loading}
                  >
                    清空
                  </Button>
                  <Button
                    icon={<CopyOutlined />}
                    onClick={copySQL}
                    disabled={loading}
                  >
                    复制
                  </Button>
                </Space>
              </div>

              <textarea
                className="sql-textarea"
                value={sqlInput}
                onChange={(e) => setSqlInput(e.target.value)}
                placeholder="请输入 SQL 建表语句..."
                disabled={loading}
                spellCheck={false}
              />

              {error && (
                <Alert
                  message="解析错误"
                  description={error}
                  type="error"
                  showIcon
                  style={{ marginTop: 16 }}
                />
              )}
            </div>
          </TabPane>

          <TabPane tab="E-R 图预览" key="2" disabled={!erData}>
            {loading ? (
              <div style={{ textAlign: 'center', padding: '50px' }}>
                <Spin size="large" />
                <div style={{ marginTop: 16 }}>正在解析 SQL 生成 E-R 图...</div>
              </div>
            ) : (
              renderERPreview()
            )}
          </TabPane>
        </Tabs>
      </Card>
    </div>
  );
};

export default SQLEditor;