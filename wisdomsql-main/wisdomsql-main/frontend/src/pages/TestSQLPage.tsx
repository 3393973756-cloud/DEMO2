import React, { useState } from 'react';
import {
  Card,
  Typography,
  Button,
  Space,
  message,
  Alert,
  Divider,
  Row,
  Col,
  Spin
} from 'antd';
import {
  ThunderboltOutlined,
  CheckCircleOutlined,
  ExclamationCircleOutlined,
  CopyOutlined
} from '@ant-design/icons';

const { Title, Text, Paragraph } = Typography;

interface SQLResult {
  name: string;
  description: string;
  tables: any[];
  sql_statements: string[];
  metadata?: any;
}

const TestSQLPage: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<SQLResult | null>(null);
  const [error, setError] = useState<string>('');

  // 测试基础SQL生成
  const testBasicGeneration = async () => {
    setLoading(true);
    setError('');
    setResult(null);

    try {
      const testRequest = {
        tables: [
          {
            name: 'users',
            comment: '用户信息表',
            columns: [
              {
                name: 'id',
                data_type: 'BIGINT',
                nullable: false,
                primary_key: true,
                auto_increment: true,
                comment: '用户唯一标识'
              },
              {
                name: 'username',
                data_type: 'VARCHAR',
                length: 50,
                nullable: false,
                comment: '用户名'
              },
              {
                name: 'email',
                data_type: 'VARCHAR',
                length: 100,
                nullable: false,
                comment: '邮箱地址'
              }
            ],
            indexes: ['username', 'email'],
            foreign_keys: []
          }
        ],
        db_name: 'test_database',
        db_type: 'mysql'
      };

      const response = await fetch('/api/v1/sql/generate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(testRequest),
      });

      if (response.ok) {
        const data = await response.json();
        setResult(data);
        message.success('✅ SQL生成成功！');
      } else {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'SQL生成失败');
      }
    } catch (err: any) {
      console.error('SQL生成错误:', err);
      setError(err.message);
      message.error(`❌ 生成失败: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  // 测试智能SQL生成
  const testSmartGeneration = async () => {
    setLoading(true);
    setError('');
    setResult(null);

    try {
      const testRequest = {
        user_description: '我需要一个电商系统，包含用户管理、商品管理和订单管理功能。',
        db_name: 'ecommerce_db',
        db_type: 'mysql'
      };

      const response = await fetch('/api/v1/sql/smart-generate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(testRequest),
      });

      if (response.ok) {
        const data = await response.json();
        setResult(data);
        message.success('✅ 智能SQL生成成功！');
      } else {
        const errorData = await response.json();
        throw new Error(errorData.detail || '智能SQL生成失败');
      }
    } catch (err: any) {
      console.error('智能SQL生成错误:', err);
      setError(err.message);
      message.error(`❌ 智能生成失败: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  // 复制SQL
  const copySQL = () => {
    if (result?.sql_statements) {
      const sqlText = result.sql_statements.join('\n');
      navigator.clipboard.writeText(sqlText).then(() => {
        message.success('SQL已复制到剪贴板');
      }).catch(() => {
        message.error('复制失败');
      });
    }
  };

  return (
    <div style={{ padding: '24px', background: '#f5f5f5', minHeight: '100vh' }}>
      <div style={{ maxWidth: '1200px', margin: '0 auto' }}>
        <Card style={{ marginBottom: '24px' }}>
          <Title level={2} style={{ color: '#1890ff', marginBottom: '16px' }}>
            <ThunderboltOutlined style={{ marginRight: '8px' }} />
            SQL生成器测试页面
          </Title>
          <Paragraph style={{ fontSize: '16px', color: '#666' }}>
            这个页面用于测试SQL生成功能是否正常工作。点击下面的按钮来测试不同的生成功能。
          </Paragraph>

          <Divider />

          <Row gutter={16}>
            <Col span={12}>
              <Card
                title="基础SQL生成测试"
                style={{ textAlign: 'center' }}
                bodyStyle={{ padding: '24px' }}
              >
                <Paragraph>
                  测试从表结构定义生成SQL语句的功能
                </Paragraph>
                <Button
                  type="primary"
                  size="large"
                  icon={<ThunderboltOutlined />}
                  onClick={testBasicGeneration}
                  loading={loading}
                  style={{ marginBottom: '12px' }}
                >
                  测试基础生成
                </Button>
                <br />
                <Text type="secondary">
                  生成一个包含id、username、email字段的users表
                </Text>
              </Card>
            </Col>

            <Col span={12}>
              <Card
                title="智能SQL生成测试"
                style={{ textAlign: 'center' }}
                bodyStyle={{ padding: '24px' }}
              >
                <Paragraph>
                  测试从自然语言描述生成SQL语句的功能
                </Paragraph>
                <Button
                  type="primary"
                  size="large"
                  icon={<ThunderboltOutlined />}
                  onClick={testSmartGeneration}
                  loading={loading}
                  style={{ marginBottom: '12px' }}
                >
                  测试智能生成
                </Button>
                <br />
                <Text type="secondary">
                  从"电商系统"描述生成完整的数据库结构
                </Text>
              </Card>
            </Col>
          </Row>

          {error && (
            <Alert
              message="生成失败"
              description={error}
              type="error"
              showIcon
              style={{ marginTop: '24px' }}
              icon={<ExclamationCircleOutlined />}
            />
          )}

          {result && (
            <Alert
              message="生成成功"
              description={`成功生成了 ${result.tables.length} 个表的SQL语句`}
              type="success"
              showIcon
              style={{ marginTop: '24px' }}
              icon={<CheckCircleOutlined />}
              action={
                <Button size="small" icon={<CopyOutlined />} onClick={copySQL}>
                  复制SQL
                </Button>
              }
            />
          )}
        </Card>

        {result && (
          <Card title="生成的SQL语句">
            <div style={{ marginBottom: '16px' }}>
              <Text strong>数据库名称: </Text>
              <Text>{result.name}</Text>
              <br />
              <Text strong>描述: </Text>
              <Text>{result.description}</Text>
              <br />
              <Text strong>表数量: </Text>
              <Text>{result.tables.length}</Text>
              <br />
              <Text strong>SQL语句数量: </Text>
              <Text>{result.sql_statements.length}</Text>
            </div>

            <div style={{
              background: '#f6f8fa',
              padding: '16px',
              borderRadius: '6px',
              border: '1px solid #e1e4e8',
              maxHeight: '600px',
              overflow: 'auto'
            }}>
              <pre style={{
                margin: 0,
                fontSize: '13px',
                lineHeight: '1.5',
                whiteSpace: 'pre-wrap'
              }}>
                {result.sql_statements.join('\n')}
              </pre>
            </div>

            <Divider />

            <div>
              <Text strong>生成的表结构:</Text>
              {result.tables.map((table, index) => (
                <Card
                  key={index}
                  size="small"
                  title={`表 ${index + 1}: ${table.name}`}
                  style={{ marginTop: '12px' }}
                >
                  <Text strong>注释: </Text>
                  <Text>{table.comment || '无'}</Text>
                  <br />
                  <Text strong>字段数量: </Text>
                  <Text>{table.columns?.length || 0}</Text>
                  {table.columns && (
                    <div style={{ marginTop: '8px' }}>
                      {table.columns.map((col: any, colIndex: number) => (
                        <div key={colIndex} style={{ padding: '4px 0', borderBottom: '1px solid #f0f0f0' }}>
                          <Text code>{col.name}</Text>
                          <Text> - {col.data_type}</Text>
                          {col.comment && <Text> ({col.comment})</Text>}
                        </div>
                      ))}
                    </div>
                  )}
                </Card>
              ))}
            </div>
          </Card>
        )}
      </div>
    </div>
  );
};

export default TestSQLPage;