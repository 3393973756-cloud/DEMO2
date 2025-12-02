import React, { useState } from 'react';
import {
  Card,
  Typography,
  Button,
  Input,
  Space,
  Table,
  Select,
  Switch,
  message,
  Modal,
  Row,
  Col,
  Divider
} from 'antd';
import {
  PlusOutlined,
  DeleteOutlined,
  CopyOutlined,
  DownloadOutlined,
  EyeOutlined,
  ThunderboltOutlined,
  CheckCircleOutlined
} from '@ant-design/icons';

const { Title, Text, Paragraph } = Typography;
const { Option } = Select;

// 数据类型选项
const DATA_TYPES = [
  'INT', 'BIGINT', 'SMALLINT', 'TINYINT',
  'VARCHAR', 'CHAR', 'TEXT', 'LONGTEXT',
  'DECIMAL', 'FLOAT', 'DOUBLE',
  'DATE', 'DATETIME', 'TIMESTAMP', 'TIME', 'YEAR',
  'BOOLEAN', 'JSON'
];

interface Column {
  name: string;
  data_type: string;
  length?: number | string;
  nullable: boolean;
  primary_key: boolean;
  auto_increment: boolean;
  default?: string;
  comment?: string;
}

interface Table {
  name: string;
  comment?: string;
  columns: Column[];
  indexes: string[];
  foreign_keys: string[];
}

interface DatabaseSchema {
  name: string;
  description: string;
  tables: Table[];
  sql_statements: string[];
  metadata?: any;
}

const SimpleSQLPage: React.FC = () => {
  const [tables, setTables] = useState<Table[]>([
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
  ]);
  const [databaseName, setDatabaseName] = useState('my_database');
  const [loading, setLoading] = useState(false);
  const [generatedSQL, setGeneratedSQL] = useState<DatabaseSchema | null>(null);
  const [previewVisible, setPreviewVisible] = useState(false);

  // 添加新表
  const addTable = () => {
    const newTable: Table = {
      name: `table_${tables.length + 1}`,
      comment: '',
      columns: [
        {
          name: 'id',
          data_type: 'BIGINT',
          nullable: false,
          primary_key: true,
          auto_increment: true,
          comment: '主键ID'
        }
      ],
      indexes: [],
      foreign_keys: []
    };
    setTables([...tables, newTable]);
  };

  // 删除表
  const removeTable = (index: number) => {
    const newTables = tables.filter((_, i) => i !== index);
    setTables(newTables);
  };

  // 添加列
  const addColumn = (tableIndex: number) => {
    const newTables = [...tables];
    const newColumn: Column = {
      name: `column_${newTables[tableIndex].columns.length + 1}`,
      data_type: 'VARCHAR',
      length: 255,
      nullable: true,
      primary_key: false,
      auto_increment: false,
      comment: ''
    };
    newTables[tableIndex].columns.push(newColumn);
    setTables(newTables);
  };

  // 删除列
  const removeColumn = (tableIndex: number, columnIndex: number) => {
    const newTables = [...tables];
    newTables[tableIndex].columns = newTables[tableIndex].columns.filter((_, i) => i !== columnIndex);
    setTables(newTables);
  };

  // 更新列
  const updateColumn = (tableIndex: number, columnIndex: number, field: keyof Column, value: any) => {
    const newTables = [...tables];
    newTables[tableIndex].columns[columnIndex] = {
      ...newTables[tableIndex].columns[columnIndex],
      [field]: value
    };
    setTables(newTables);
  };

  // 更新表信息
  const updateTable = (tableIndex: number, field: keyof Table, value: any) => {
    const newTables = [...tables];
    (newTables[tableIndex] as any)[field] = value;
    setTables(newTables);
  };

  // 生成SQL
  const generateSQL = async () => {
    if (tables.length === 0) {
      message.error('请至少添加一个表');
      return;
    }

    setLoading(true);
    try {
      const requestData = {
        tables: tables.map(table => ({
          name: table.name,
          comment: table.comment,
          columns: table.columns.map(col => ({
            name: col.name,
            data_type: col.data_type,
            length: col.length,
            nullable: col.nullable,
            primary_key: col.primary_key,
            auto_increment: col.auto_increment,
            default: col.default,
            comment: col.comment
          })),
          indexes: table.indexes || [],
          foreign_keys: table.foreign_keys || []
        })),
        db_name: databaseName,
        db_type: 'mysql'
      };

      const response = await fetch('/api/v1/sql/generate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestData),
      });

      if (response.ok) {
        const result = await response.json();
        setGeneratedSQL(result);
        setPreviewVisible(true);
        message.success(`成功生成 ${result.tables?.length || tables.length} 个表的SQL语句！`);
      } else {
        const error = await response.json();
        throw new Error(error.detail || 'SQL生成失败');
      }

    } catch (error: any) {
      console.error('SQL生成错误:', error);
      message.error(`生成失败: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  // 复制SQL
  const copySQL = () => {
    if (generatedSQL?.sql_statements) {
      const sqlText = generatedSQL.sql_statements.join('\n');
      navigator.clipboard.writeText(sqlText).then(() => {
        message.success('SQL已复制到剪贴板');
      }).catch(() => {
        message.error('复制失败');
      });
    }
  };

  // 下载SQL
  const downloadSQL = () => {
    if (generatedSQL?.sql_statements) {
      const sqlText = generatedSQL.sql_statements.join('\n');
      const blob = new Blob([sqlText], { type: 'text/plain' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${databaseName}.sql`;
      a.click();
      window.URL.revokeObjectURL(url);
      message.success('SQL文件下载成功');
    }
  };

  // 表格列配置
  const tableColumns = [
    {
      title: '列名',
      dataIndex: 'name',
      key: 'name',
      render: (text: string, record: any, index: number, tableIndex: number) => (
        <Input
          value={text}
          onChange={(e) => updateColumn(tableIndex, index, 'name', e.target.value)}
          placeholder="列名"
        />
      )
    },
    {
      title: '数据类型',
      dataIndex: 'data_type',
      key: 'data_type',
      render: (text: string, record: any, index: number, tableIndex: number) => (
        <Select
          value={text}
          onChange={(value) => updateColumn(tableIndex, index, 'data_type', value)}
          style={{ width: 120 }}
        >
          {DATA_TYPES.map(type => (
            <Option key={type} value={type}>{type}</Option>
          ))}
        </Select>
      )
    },
    {
      title: '长度',
      dataIndex: 'length',
      key: 'length',
      render: (text: any, record: any, index: number, tableIndex: number) => {
        if (['TEXT', 'LONGTEXT', 'DATE', 'DATETIME', 'TIMESTAMP', 'TIME', 'YEAR', 'BOOLEAN', 'JSON'].includes(record.data_type)) {
          return <Text type="secondary">-</Text>;
        }
        return (
          <Input
            value={text}
            onChange={(e) => updateColumn(tableIndex, index, 'length', e.target.value)}
            placeholder="长度"
            style={{ width: 80 }}
          />
        );
      }
    },
    {
      title: '主键',
      dataIndex: 'primary_key',
      key: 'primary_key',
      render: (checked: boolean, record: any, index: number, tableIndex: number) => (
        <Switch
          checked={checked}
          onChange={(value) => {
            updateColumn(tableIndex, index, 'primary_key', value);
            if (value) {
              updateColumn(tableIndex, index, 'auto_increment', true);
              updateColumn(tableIndex, index, 'nullable', false);
            }
          }}
        />
      )
    },
    {
      title: '自增',
      dataIndex: 'auto_increment',
      key: 'auto_increment',
      render: (checked: boolean, record: any, index: number, tableIndex: number) => (
        <Switch
          checked={checked}
          disabled={!record.primary_key}
          onChange={(value) => updateColumn(tableIndex, index, 'auto_increment', value)}
        />
      )
    },
    {
      title: '可空',
      dataIndex: 'nullable',
      key: 'nullable',
      render: (checked: boolean, record: any, index: number, tableIndex: number) => (
        <Switch
          checked={checked}
          disabled={record.primary_key}
          onChange={(value) => updateColumn(tableIndex, index, 'nullable', value)}
        />
      )
    },
    {
      title: '注释',
      dataIndex: 'comment',
      key: 'comment',
      render: (text: string, record: any, index: number, tableIndex: number) => (
        <Input
          value={text}
          onChange={(e) => updateColumn(tableIndex, index, 'comment', e.target.value)}
          placeholder="注释"
        />
      )
    },
    {
      title: '操作',
      key: 'actions',
      render: (record: any, index: number, tableIndex: number) => (
        <Button
          type="text"
          danger
          icon={<DeleteOutlined />}
          onClick={() => removeColumn(tableIndex, index)}
          disabled={record.primary_key}
        />
      )
    }
  ];

  return (
    <div style={{ padding: '24px', background: '#f5f5f5', minHeight: '100vh' }}>
      <div style={{ background: 'white', padding: '24px', borderRadius: '8px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)' }}>
        <div style={{ marginBottom: '24px' }}>
          <Title level={2} style={{ margin: 0, color: '#1890ff' }}>
            <CheckCircleOutlined style={{ marginRight: '8px' }} />
            简单SQL生成器
          </Title>
          <Paragraph style={{ margin: '12px 0 0 0', color: '#666' }}>
            可视化设计数据库表结构，一键生成标准SQL语句
          </Paragraph>
        </div>

        <Row gutter={16} style={{ marginBottom: '24px' }}>
          <Col span={6}>
            <label>数据库名称:</label>
            <Input
              value={databaseName}
              onChange={(e) => setDatabaseName(e.target.value)}
              placeholder="输入数据库名称"
              style={{ marginTop: '8px' }}
            />
          </Col>
          <Col span={18}>
            <label>操作:</label>
            <div style={{ marginTop: '8px' }}>
              <Space>
                <Button
                  type="primary"
                  icon={<ThunderboltOutlined />}
                  onClick={generateSQL}
                  loading={loading}
                  size="large"
                >
                  生成SQL
                </Button>
                <Button icon={<PlusOutlined />} onClick={addTable}>
                  添加表
                </Button>
              </Space>
            </div>
          </Col>
        </Row>

        <Divider />

        {tables.length === 0 ? (
          <div style={{ textAlign: 'center', padding: '60px 0' }}>
            <Title level={4} type="secondary">还没有创建任何表</Title>
            <Button
              type="primary"
              icon={<PlusOutlined />}
              onClick={addTable}
              size="large"
            >
              创建第一个表
            </Button>
          </div>
        ) : (
          <Space direction="vertical" style={{ width: '100%' }} size="large">
            {tables.map((table, tableIndex) => (
              <Card
                key={tableIndex}
                title={
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
                      <Input
                        value={table.name}
                        onChange={(e) => updateTable(tableIndex, 'name', e.target.value)}
                        style={{ width: 200 }}
                        placeholder="表名"
                      />
                      <Input
                        value={table.comment}
                        onChange={(e) => updateTable(tableIndex, 'comment', e.target.value)}
                        style={{ width: 300 }}
                        placeholder="表注释"
                      />
                    </div>
                    <Button
                      type="text"
                      danger
                      icon={<DeleteOutlined />}
                      onClick={() => removeTable(tableIndex)}
                    >
                      删除表
                    </Button>
                  </div>
                }
                size="small"
              >
                <div style={{ marginBottom: '16px' }}>
                  <Button
                    type="dashed"
                    icon={<PlusOutlined />}
                    onClick={() => addColumn(tableIndex)}
                    style={{ width: '100%' }}
                  >
                    添加列
                  </Button>
                </div>

                <Table
                  columns={tableColumns.map(col => ({
                    ...col,
                    render: (text: any, record: any, index: number) => col.render(text, record, index, tableIndex)
                  }))}
                  dataSource={table.columns}
                  pagination={false}
                  size="small"
                  rowKey={(record, index) => index}
                />
              </Card>
            ))}
          </Space>
        )}
      </div>

      {/* SQL预览模态框 */}
      <Modal
        title="生成的SQL语句"
        visible={previewVisible}
        onCancel={() => setPreviewVisible(false)}
        width={1000}
        footer={[
          <Button key="close" onClick={() => setPreviewVisible(false)}>
            关闭
          </Button>,
          <Button key="copy" type="default" icon={<CopyOutlined />} onClick={copySQL}>
            复制SQL
          </Button>,
          <Button key="download" type="primary" icon={<DownloadOutlined />} onClick={downloadSQL}>
            下载SQL文件
          </Button>,
        ]}
      >
        {generatedSQL && (
          <div>
            <div style={{ marginBottom: '16px', padding: '12px', background: '#f6ffed', border: '1px solid #b7eb8f', borderRadius: '6px' }}>
              <Text strong style={{ color: '#52c41a' }}>
                ✓ 成功生成 {generatedSQL.tables.length} 个表的SQL语句
              </Text>
              <br />
              <Text type="secondary">数据库: {generatedSQL.name}</Text>
            </div>

            <pre style={{
              background: '#f6f8fa',
              padding: '16px',
              borderRadius: '6px',
              overflow: 'auto',
              maxHeight: '400px',
              fontSize: '13px',
              lineHeight: '1.5',
              border: '1px solid #e1e4e8'
            }}>
              {generatedSQL.sql_statements.join('\n')}
            </pre>
          </div>
        )}
      </Modal>
    </div>
  );
};

export default SimpleSQLPage;