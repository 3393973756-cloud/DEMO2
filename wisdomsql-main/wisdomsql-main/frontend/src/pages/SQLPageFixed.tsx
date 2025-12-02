import React, { useState, useEffect } from 'react';
import {
  Card,
  Typography,
  Button,
  Input,
  Space,
  Tabs,
  Table,
  Form,
  Select,
  Switch,
  InputNumber,
  message,
  Modal,
  Tag,
  Tooltip,
  Divider,
  Alert,
  Row,
  Col,
  Empty,
  Spin
} from 'antd';
import {
  PlusOutlined,
  DeleteOutlined,
  CopyOutlined,
  DownloadOutlined,
  EyeOutlined,
  SettingOutlined,
  ThunderboltOutlined,
  CheckCircleOutlined,
  ExclamationCircleOutlined,
  RobotOutlined,
  BulbOutlined,
  AlertOutlined
} from '@ant-design/icons';
import styles from './SQLPage.module.scss';

const { Title, Text, Paragraph } = Typography;
const { TextArea } = Input;
const { Option } = Select;
const { TabPane } = Tabs;

// 数据类型定义
const DATA_TYPES = [
  { value: 'INT', label: 'INT', category: '整数' },
  { value: 'BIGINT', label: 'BIGINT', category: '整数' },
  { value: 'SMALLINT', label: 'SMALLINT', category: '整数' },
  { value: 'TINYINT', label: 'TINYINT', category: '整数' },
  { value: 'VARCHAR', label: 'VARCHAR', category: '字符串' },
  { value: 'CHAR', label: 'CHAR', category: '字符串' },
  { value: 'TEXT', label: 'TEXT', category: '字符串' },
  { value: 'LONGTEXT', label: 'LONGTEXT', category: '字符串' },
  { value: 'DECIMAL', label: 'DECIMAL', category: '小数' },
  { value: 'FLOAT', label: 'FLOAT', category: '小数' },
  { value: 'DOUBLE', label: 'DOUBLE', category: '小数' },
  { value: 'DATE', label: 'DATE', category: '日期时间' },
  { value: 'DATETIME', label: 'DATETIME', category: '日期时间' },
  { value: 'TIMESTAMP', label: 'TIMESTAMP', category: '日期时间' },
  { value: 'TIME', label: 'TIME', category: '日期时间' },
  { value: 'YEAR', label: 'YEAR', category: '日期时间' },
  { value: 'BOOLEAN', label: 'BOOLEAN', category: '布尔' },
  { value: 'JSON', label: 'JSON', category: 'JSON' }
];

// 数据类型分类
const TYPE_CATEGORIES = {
  '整数': ['INT', 'BIGINT', 'SMALLINT', 'TINYINT'],
  '字符串': ['VARCHAR', 'CHAR', 'TEXT', 'LONGTEXT'],
  '小数': ['DECIMAL', 'FLOAT', 'DOUBLE'],
  '日期时间': ['DATE', 'DATETIME', 'TIMESTAMP', 'TIME', 'YEAR'],
  '布尔': ['BOOLEAN'],
  'JSON': ['JSON']
};

// 接口定义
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

const SQLPageFixed: React.FC = () => {
  const [tables, setTables] = useState<Table[]>([]);
  const [databaseName, setDatabaseName] = useState('generated_db');
  const [dbType, setDbType] = useState('mysql');
  const [loading, setLoading] = useState(false);
  const [generatedSQL, setGeneratedSQL] = useState<DatabaseSchema | null>(null);
  const [previewVisible, setPreviewVisible] = useState(false);
  const [activeTab, setActiveTab] = useState('tables');
  const [form] = Form.useForm();

  // AI 相关状态
  const [aiLoading, setAiLoading] = useState(false);
  const [naturalDescription, setNaturalDescription] = useState('');
  const [smartGenerateVisible, setSmartGenerateVisible] = useState(false);

  // 初始化示例表
  useEffect(() => {
    const exampleTable: Table = {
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
        },
        {
          name: 'phone',
          data_type: 'VARCHAR',
          length: 20,
          nullable: true,
          comment: '手机号码'
        },
        {
          name: 'created_at',
          data_type: 'DATETIME',
          nullable: false,
          comment: '创建时间'
        },
        {
          name: 'updated_at',
          data_type: 'DATETIME',
          nullable: true,
          comment: '更新时间'
        }
      ],
      indexes: ['username', 'email'],
      foreign_keys: []
    };
    setTables([exampleTable]);
  }, []);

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

  // 生成SQL
  const generateSQL = async () => {
    if (!tables.length) {
      message.error('请至少添加一个表');
      return;
    }

    setLoading(true);
    try {
      const response = await fetch('/api/v1/sql/generate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          tables: tables,
          db_name: databaseName,
          db_type: dbType
        }),
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || '生成失败');
      }

      const data = await response.json();
      setGeneratedSQL(data);
      setPreviewVisible(true);
      message.success('SQL生成成功！');

    } catch (error: any) {
      console.error('SQL生成失败:', error);
      message.error(`生成失败: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  // 智能生成
  const smartGenerate = async () => {
    if (!naturalDescription.trim()) {
      message.error('请输入业务描述');
      return;
    }

    setAiLoading(true);
    try {
      const response = await fetch('/api/v1/sql/smart-generate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          user_description: naturalDescription,
          db_name: databaseName,
          db_type: dbType
        }),
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || '智能生成失败');
      }

      const data = await response.json();
      setGeneratedSQL(data);
      setPreviewVisible(true);
      setSmartGenerateVisible(false);
      message.success('智能生成成功！');

    } catch (error: any) {
      console.error('智能生成失败:', error);
      message.error(`智能生成失败: ${error.message}`);
    } finally {
      setAiLoading(false);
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

  // 验证表结构
  const validateStructure = async () => {
    try {
      const response = await fetch('/api/v1/sql/validate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          tables: tables,
          db_name: databaseName,
          db_type: dbType
        }),
      });

      const result = await response.json();
      if (result.valid) {
        message.success('表结构验证通过');
      } else {
        message.error(`验证失败: ${result.message}`);
      }
    } catch (error: any) {
      message.error('验证失败');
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
          showSearch
        >
          {Object.entries(TYPE_CATEGORIES).map(([category, types]) => (
            <Select.OptGroup key={category} label={category}>
              {types.map(type => (
                <Option key={type} value={type}>{type}</Option>
              ))}
            </Select.OptGroup>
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
    <div className={styles.sqlPage}>
      <div className={styles.header}>
        <Title level={2}>
          <RobotOutlined /> SQL 生成器 (修复版)
        </Title>
        <Paragraph>
          可视化设计数据库表结构，自动生成标准的SQL建表语句。支持智能生成和数据验证。
        </Paragraph>
      </div>

      <Row gutter={16}>
        <Col span={24}>
          <Card>
            <Row gutter={16} style={{ marginBottom: 16 }}>
              <Col span={8}>
                <label>数据库名称:</label>
                <Input
                  value={databaseName}
                  onChange={(e) => setDatabaseName(e.target.value)}
                  placeholder="输入数据库名称"
                  style={{ marginTop: 8 }}
                />
              </Col>
              <Col span={8}>
                <label>数据库类型:</label>
                <Select
                  value={dbType}
                  onChange={setDbType}
                  style={{ width: '100%', marginTop: 8 }}
                >
                  <Option value="mysql">MySQL</Option>
                  <Option value="postgresql">PostgreSQL</Option>
                </Select>
              </Col>
              <Col span={8}>
                <label>操作:</label>
                <div style={{ marginTop: 8 }}>
                  <Space>
                    <Button type="primary" icon={<ThunderboltOutlined />} onClick={generateSQL} loading={loading}>
                      生成SQL
                    </Button>
                    <Button icon={<RobotOutlined />} onClick={() => setSmartGenerateVisible(true)}>
                      智能生成
                    </Button>
                    <Button icon={<EyeOutlined />} onClick={validateStructure}>
                      验证结构
                    </Button>
                    <Button icon={<PlusOutlined />} onClick={addTable}>
                      添加表
                    </Button>
                  </Space>
                </div>
              </Col>
            </Row>

            <Tabs activeKey={activeTab} onChange={setActiveTab}>
              <TabPane tab="表结构设计" key="tables">
                {tables.length === 0 ? (
                  <Empty
                    description="还没有创建任何表"
                    image={Empty.PRESENTED_IMAGE_SIMPLE}
                  >
                    <Button type="primary" icon={<PlusOutlined />} onClick={addTable}>
                      创建第一个表
                    </Button>
                  </Empty>
                ) : (
                  <Space direction="vertical" style={{ width: '100%' }} size="large">
                    {tables.map((table, tableIndex) => (
                      <Card
                        key={tableIndex}
                        title={
                          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                            <div>
                              <Input
                                value={table.name}
                                onChange={(e) => {
                                  const newTables = [...tables];
                                  newTables[tableIndex].name = e.target.value;
                                  setTables(newTables);
                                }}
                                style={{ width: 200 }}
                                placeholder="表名"
                              />
                              <Input
                                value={table.comment}
                                onChange={(e) => {
                                  const newTables = [...tables];
                                  newTables[tableIndex].comment = e.target.value;
                                  setTables(newTables);
                                }}
                                style={{ width: 300, marginLeft: 8 }}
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
                        <div style={{ marginBottom: 16 }}>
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
              </TabPane>
            </Tabs>
          </Card>
        </Col>
      </Row>

      {/* SQL预览模态框 */}
      <Modal
        title="SQL预览"
        visible={previewVisible}
        onCancel={() => setPreviewVisible(false)}
        width={1000}
        footer={[
          <Button key="close" onClick={() => setPreviewVisible(false)}>
            关闭
          </Button>,
          <Button key="copy" type="default" icon={<CopyOutlined />} onClick={copySQL}>
            复制
          </Button>,
          <Button key="download" type="primary" icon={<DownloadOutlined />} onClick={downloadSQL}>
            下载
          </Button>,
        ]}
      >
        {generatedSQL && (
          <div>
            <Alert
              message={`数据库: ${generatedSQL.name}`}
              description={generatedSQL.description}
              type="success"
              showIcon
              style={{ marginBottom: 16 }}
            />
            <pre style={{
              background: '#f6f8fa',
              padding: 16,
              borderRadius: 6,
              overflow: 'auto',
              maxHeight: 400,
              fontSize: 13,
              lineHeight: 1.5
            }}>
              {generatedSQL.sql_statements.join('\n')}
            </pre>
          </div>
        )}
      </Modal>

      {/* 智能生成模态框 */}
      <Modal
        title="智能SQL生成"
        visible={smartGenerateVisible}
        onCancel={() => setSmartGenerateVisible(false)}
        width={800}
        footer={[
          <Button key="cancel" onClick={() => setSmartGenerateVisible(false)}>
            取消
          </Button>,
          <Button key="generate" type="primary" icon={<ThunderboltOutlined />} onClick={smartGenerate} loading={aiLoading}>
            智能生成
          </Button>,
        ]}
      >
        <div style={{ marginBottom: 16 }}>
          <Text strong>请描述您的业务需求：</Text>
          <Text type="secondary" style={{ display: 'block', marginTop: 4 }}>
            例如：我需要一个用户管理系统，包含用户注册、登录、个人信息管理功能。还需要订单管理，支持商品购买和订单查询。
          </Text>
        </div>

        <TextArea
          value={naturalDescription}
          onChange={(e) => setNaturalDescription(e.target.value)}
          placeholder="请详细描述您的业务需求，包括需要的数据表、字段和功能..."
          rows={8}
          style={{ marginBottom: 16 }}
        />

        <Alert
          message="提示"
          description="AI将根据您的描述自动识别实体、关系和属性，生成合理的数据库表结构。"
          type="info"
          showIcon
        />
      </Modal>
    </div>
  );
};

export default SQLPageFixed;