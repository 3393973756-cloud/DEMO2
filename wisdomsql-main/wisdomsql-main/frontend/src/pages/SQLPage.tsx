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
  Empty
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
// 移除 CopyToClipboard 依赖，使用原生复制功能
import styles from './SQLPage.module.scss';

const { Title, Text, Paragraph } = Typography;
const { TextArea } = Input;
const { Option } = Select;
const { TabPane } = Tabs;

interface Column {
  name: string;
  data_type: string;
  length?: number;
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
}

const SQLPage: React.FC = () => {
  const [tables, setTables] = useState<Table[]>([]);
  const [databaseName, setDatabaseName] = useState('generated_db');
  const [loading, setLoading] = useState(false);
  const [generatedSQL, setGeneratedSQL] = useState<DatabaseSchema | null>(null);
  const [previewVisible, setPreviewVisible] = useState(false);
  const [settingsVisible, setSettingsVisible] = useState(false);
  const [activeTab, setActiveTab] = useState('tables');
  const [form] = Form.useForm();

  // AI 相关状态
  const [aiAnalysis, setAiAnalysis] = useState<any>(null);
  const [aiLoading, setAiLoading] = useState(false);
  const [naturalDescription, setNaturalDescription] = useState('');
  const [smartGenerateVisible, setSmartGenerateVisible] = useState(false);
  const [analysisResult, setAnalysisResult] = useState<any>(null);

  // 数据类型选项
  const dataTypes = [
    'INT', 'BIGINT', 'SMALLINT', 'TINYINT',
    'VARCHAR', 'CHAR', 'TEXT', 'LONGTEXT', 'MEDIUMTEXT',
    'DECIMAL', 'FLOAT', 'DOUBLE',
    'DATE', 'DATETIME', 'TIMESTAMP', 'TIME', 'YEAR',
    'BOOLEAN', 'JSON'
  ];

  // 初始化示例表
  useEffect(() => {
    const exampleTable: Table = {
      name: 'users',
      comment: '用户表',
      columns: [
        {
          name: 'id',
          data_type: 'BIGINT',
          nullable: false,
          primary_key: true,
          auto_increment: true,
          comment: '用户ID'
        },
        {
          name: 'username',
          data_type: 'VARCHAR',
          length: 50,
          nullable: false,
          primary_key: false,
          auto_increment: false,
          comment: '用户名'
        },
        {
          name: 'email',
          data_type: 'VARCHAR',
          length: 100,
          nullable: false,
          primary_key: false,
          auto_increment: false,
          comment: '邮箱地址'
        },
        {
          name: 'created_at',
          data_type: 'DATETIME',
          nullable: false,
          primary_key: false,
          auto_increment: false,
          default: 'CURRENT_TIMESTAMP',
          comment: '创建时间'
        }
      ],
      indexes: [],
      foreign_keys: []
    };
    setTables([exampleTable]);
  }, []);

  // 添加新表
  const addTable = () => {
    const newTable: Table = {
      name: `table_${tables.length + 1}`,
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
  const removeColumn = (tableIndex: number, colIndex: number) => {
    const newTables = [...tables];
    newTables[tableIndex].columns = newTables[tableIndex].columns.filter((_, i) => i !== colIndex);
    setTables(newTables);
  };

  // 更新表信息
  const updateTable = (tableIndex: number, field: keyof Table, value: any) => {
    const newTables = [...tables];
    (newTables[tableIndex] as any)[field] = value;
    setTables(newTables);
  };

  // 更新列信息
  const updateColumn = (tableIndex: number, colIndex: number, field: keyof Column, value: any) => {
    const newTables = [...tables];
    (newTables[tableIndex].columns[colIndex] as any)[field] = value;
    setTables(newTables);
  };

  // 生成SQL语句
  const generateSQL = async () => {
    if (tables.length === 0) {
      message.error('请至少添加一个表');
      return;
    }

    setLoading(true);
    try {
      // 直接调用统一SQL生成器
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
          indexes: table.indexes,
          foreign_keys: table.foreign_keys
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
        setActiveTab('preview');
        message.success(`成功生成 ${result.tables?.length || tables.length} 个表的SQL语句！`);
      } else {
        const error = await response.json();
        throw new Error(error.detail || 'SQL生成失败');
      }
    } catch (error) {
      console.error('SQL生成错误:', error);
      message.error('SQL生成失败，请检查表结构定义');
    } finally {
      setLoading(false);
    }
  };

  // 复制SQL语句
  const copySQL = async () => {
    if (generatedSQL) {
      try {
        await navigator.clipboard.writeText(generatedSQL.sql_statements.join('\n'));
        message.success('SQL语句已复制到剪贴板');
      } catch (err) {
        // 降级方案：使用 document.execCommand
        const textArea = document.createElement('textarea');
        textArea.value = generatedSQL.sql_statements.join('\n');
        document.body.appendChild(textArea);
        textArea.select();
        document.execCommand('copy');
        document.body.removeChild(textArea);
        message.success('SQL语句已复制到剪贴板');
      }
    }
  };

  // 下载SQL文件
  const downloadSQL = () => {
    if (generatedSQL) {
      const sqlContent = generatedSQL.sql_statements.join('\n');
      const blob = new Blob([sqlContent], { type: 'text/sql' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${generatedSQL.name}.sql`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      message.success('SQL文件下载成功');
    }
  };

  // AI 智能分析SQL
  const analyzeSQL = async () => {
    if (!generatedSQL) {
      message.warning('请先生成SQL语句');
      return;
    }

    setAiLoading(true);
    try {
      const response = await fetch('/api/v1/sql/analyze-and-optimize', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          sql_statements: generatedSQL.sql_statements
        }),
      });

      if (response.ok) {
        const result = await response.json();
        setAnalysisResult(result);
        message.success('AI 分析完成！');
      } else {
        throw new Error('分析失败');
      }
    } catch (error) {
      console.error('AI分析错误:', error);
      message.error('AI分析失败');
    } finally {
      setAiLoading(false);
    }
  };

  // 智能生成SQL
  const smartGenerate = async () => {
    if (!naturalDescription.trim()) {
      message.warning('请输入系统描述');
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
          db_name: databaseName
        }),
      });

      if (response.ok) {
        const result = await response.json();
        setGeneratedSQL(result.generated_sql);
        setAiAnalysis(result.analysis);
        setActiveTab('preview');
        setSmartGenerateVisible(false);
        message.success(`智能生成了 ${result.generated_sql.tables.length} 个表！`);
      } else {
        throw new Error('智能生成失败');
      }
    } catch (error) {
      console.error('智能生成错误:', error);
      message.error('智能生成失败');
    } finally {
      setAiLoading(false);
    }
  };

  // 表格列配置
  const tableColumns = [
    {
      title: '表名',
      dataIndex: 'name',
      key: 'name',
      render: (text: string, record: Table, index: number) => (
        <Input
          value={text}
          onChange={(e) => updateTable(index, 'name', e.target.value)}
          placeholder="表名"
        />
      ),
    },
    {
      title: '注释',
      dataIndex: 'comment',
      key: 'comment',
      render: (text: string, record: Table, index: number) => (
        <Input
          value={text}
          onChange={(e) => updateTable(index, 'comment', e.target.value)}
          placeholder="表注释"
        />
      ),
    },
    {
      title: '列数',
      dataIndex: 'columns',
      key: 'columns',
      render: (columns: Column[]) => (
        <Tag color="blue">{columns.length} 列</Tag>
      ),
    },
    {
      title: '操作',
      key: 'actions',
      render: (text: any, record: Table, index: number) => (
        <Space>
          <Button
            type="link"
            size="small"
            icon={<EyeOutlined />}
            onClick={() => {
              // 可以展开显示列详情
            }}
          >
            详情
          </Button>
          <Button
            type="link"
            size="small"
            danger
            icon={<DeleteOutlined />}
            onClick={() => removeTable(index)}
          >
            删除
          </Button>
        </Space>
      ),
    },
  ];

  // 列表列配置
  const columnColumns = [
    {
      title: '列名',
      dataIndex: 'name',
      key: 'name',
      render: (text: string, record: Column, colIndex: number, tableIndex: number) => (
        <Input
          value={text}
          onChange={(e) => updateColumn(tableIndex, colIndex, 'name', e.target.value)}
          placeholder="列名"
          style={{ width: 120 }}
        />
      ),
    },
    {
      title: '类型',
      dataIndex: 'data_type',
      key: 'data_type',
      render: (text: string, record: Column, colIndex: number, tableIndex: number) => (
        <Select
          value={text}
          onChange={(value) => updateColumn(tableIndex, colIndex, 'data_type', value)}
          style={{ width: 120 }}
          size="small"
        >
          {dataTypes.map(type => (
            <Option key={type} value={type}>{type}</Option>
          ))}
        </Select>
      ),
    },
    {
      title: '长度',
      dataIndex: 'length',
      key: 'length',
      render: (text: number | undefined, record: Column, colIndex: number, tableIndex: number) => (
        (record.data_type === 'VARCHAR' || record.data_type === 'DECIMAL' || record.data_type === 'CHAR') ? (
          <InputNumber
            value={text}
            onChange={(value) => updateColumn(tableIndex, colIndex, 'length', value)}
            placeholder="长度"
            style={{ width: 80 }}
            size="small"
            min={1}
            max={65535}
          />
        ) : (
          <Text type="secondary">-</Text>
        )
      ),
    },
    {
      title: '主键',
      dataIndex: 'primary_key',
      key: 'primary_key',
      render: (checked: boolean, record: Column, colIndex: number, tableIndex: number) => (
        <Switch
          checked={checked}
          onChange={(value) => updateColumn(tableIndex, colIndex, 'primary_key', value)}
          size="small"
        />
      ),
    },
    {
      title: '自增',
      dataIndex: 'auto_increment',
      key: 'auto_increment',
      render: (checked: boolean, record: Column, colIndex: number, tableIndex: number) => (
        <Switch
          checked={checked}
          onChange={(value) => updateColumn(tableIndex, colIndex, 'auto_increment', value)}
          size="small"
          disabled={!record.primary_key}
        />
      ),
    },
    {
      title: '可空',
      dataIndex: 'nullable',
      key: 'nullable',
      render: (checked: boolean, record: Column, colIndex: number, tableIndex: number) => (
        <Switch
          checked={checked}
          onChange={(value) => updateColumn(tableIndex, colIndex, 'nullable', value)}
          size="small"
          disabled={record.primary_key}
        />
      ),
    },
    {
      title: '默认值',
      dataIndex: 'default',
      key: 'default',
      render: (text: string, record: Column, colIndex: number, tableIndex: number) => (
        <Input
          value={text}
          onChange={(e) => updateColumn(tableIndex, colIndex, 'default', e.target.value)}
          placeholder="默认值"
          style={{ width: 100 }}
          size="small"
        />
      ),
    },
    {
      title: '注释',
      dataIndex: 'comment',
      key: 'comment',
      render: (text: string, record: Column, colIndex: number, tableIndex: number) => (
        <Input
          value={text}
          onChange={(e) => updateColumn(tableIndex, colIndex, 'comment', e.target.value)}
          placeholder="注释"
          style={{ width: 150 }}
          size="small"
        />
      ),
    },
    {
      title: '操作',
      key: 'actions',
      render: (text: any, record: Column, colIndex: number, tableIndex: number) => (
        <Button
          type="link"
          size="small"
          danger
          icon={<DeleteOutlined />}
          onClick={() => removeColumn(tableIndex, colIndex)}
        >
          删除
        </Button>
      ),
    },
  ];

  return (
    <div className={styles.sqlPage}>
      <Card>
        <Title level={2}>💾 SQL 语句生成器</Title>
        <Paragraph type="secondary">
          可视化设计数据库表结构，自动生成高质量的 SQL 建表语句。
        </Paragraph>

        {/* 快速操作栏 */}
        <Row gutter={16} style={{ marginBottom: 16 }}>
          <Col span={6}>
            <Input
              placeholder="数据库名称"
              value={databaseName}
              onChange={(e) => setDatabaseName(e.target.value)}
              prefix={<SettingOutlined />}
            />
          </Col>
          <Col span={18}>
            <Space>
              <Button
                type="primary"
                icon={<PlusOutlined />}
                onClick={addTable}
                disabled={tables.length >= 20}
              >
                添加表 ({tables.length}/20)
              </Button>
              <Button
                icon={<ThunderboltOutlined />}
                onClick={generateSQL}
                loading={loading}
                disabled={tables.length === 0}
                type="primary"
                ghost
              >
                生成SQL
              </Button>
              <Button
                icon={<RobotOutlined />}
                onClick={() => setSmartGenerateVisible(true)}
                type="primary"
                ghost
                style={{ borderColor: '#722ed1', color: '#722ed1' }}
              >
                AI智能生成
              </Button>
              <Button
                icon={<BulbOutlined />}
                onClick={analyzeSQL}
                loading={aiLoading}
                disabled={!generatedSQL}
                style={{ borderColor: '#faad14', color: '#faad14' }}
              >
                AI分析优化
              </Button>
              <Button
                icon={<EyeOutlined />}
                onClick={() => setPreviewVisible(true)}
                disabled={!generatedSQL}
              >
                预览SQL
              </Button>
              <Button
                icon={<CopyOutlined />}
                onClick={copySQL}
                disabled={!generatedSQL}
              >
                复制SQL
              </Button>
              <Button
                icon={<DownloadOutlined />}
                onClick={downloadSQL}
                disabled={!generatedSQL}
              >
                下载SQL
              </Button>
            </Space>
          </Col>
        </Row>

        <Tabs activeKey={activeTab} onChange={setActiveTab}>
          <TabPane tab="表结构设计" key="tables">
            <Table
              dataSource={tables}
              columns={tableColumns}
              pagination={false}
              rowKey={(record, index) => index}
              expandable={{
                expandedRowRender: (record: Table, tableIndex: number) => (
                  <div style={{ margin: 0 }}>
                    <Row justify="space-between" align="middle" style={{ marginBottom: 8 }}>
                      <Col>
                        <Text strong>{record.name} 表字段设计</Text>
                      </Col>
                      <Col>
                        <Button
                          type="dashed"
                          icon={<PlusOutlined />}
                          onClick={() => addColumn(tableIndex)}
                          size="small"
                        >
                          添加字段
                        </Button>
                      </Col>
                    </Row>
                    <Table
                      dataSource={record.columns}
                      columns={columnColumns.map(col => ({
                        ...col,
                        render: (text: any, record: Column, colIndex: number) =>
                          col.render(text, record, colIndex, tableIndex)
                      }))}
                      pagination={false}
                      rowKey={(record, index) => index}
                      size="small"
                    />
                  </div>
                ),
                rowExpandable: () => true,
              }}
            />
          </TabPane>

          <TabPane tab="SQL预览" key="preview" disabled={!generatedSQL}>
            {generatedSQL ? (
              <div>
                <Alert
                  message="SQL语句生成成功"
                  description={`成功生成 ${generatedSQL.tables.length} 个表，共 ${generatedSQL.sql_statements.length} 条SQL语句`}
                  type="success"
                  showIcon
                  style={{ marginBottom: 16 }}
                />
                <div style={{ background: '#f6f8fa', padding: 16, borderRadius: 6 }}>
                  <pre style={{
                    margin: 0,
                    fontFamily: 'Monaco, Consolas, "Courier New", monospace',
                    fontSize: '13px',
                    lineHeight: '1.5'
                  }}>
                    {generatedSQL.sql_statements.join('\n')}
                  </pre>
                </div>
              </div>
            ) : (
              <Empty description="请先设计表结构并生成SQL" />
            )}
          </TabPane>

          <TabPane tab="AI分析建议" key="analysis" disabled={!analysisResult}>
            {analysisResult ? (
              <div>
                <Alert
                  message="AI 分析完成"
                  description="基于机器学习的智能分析和优化建议"
                  type="info"
                  showIcon
                  style={{ marginBottom: 16 }}
                />

                <Row gutter={[16, 16]}>
                  <Col span={12}>
                    <Card title="📊 统计信息" size="small">
                      <Row gutter={8}>
                        <Col span={12}><Text>表数量:</Text> <Tag color="blue">{analysisResult.statistics.total_tables}</Tag></Col>
                        <Col span={12}><Text>SQL语句:</Text> <Tag color="green">{analysisResult.statistics.total_statements}</Tag></Col>
                        <Col span={12}><Text>索引建议:</Text> <Tag color="orange">{analysisResult.statistics.indexes_suggestions}</Tag></Col>
                        <Col span={12}><Text>性能提示:</Text> <Tag color="red">{analysisResult.statistics.performance_tips}</Tag></Col>
                      </Row>
                    </Card>
                  </Col>

                  <Col span={12}>
                    <Card title="✅ 验证结果" size="small">
                      {analysisResult.validation.errors.length > 0 ? (
                        <div>
                          {analysisResult.validation.errors.map((error: string, index: number) => (
                            <div key={index} style={{ color: '#ff4d4f', marginBottom: 4 }}>
                              <AlertOutlined /> {error}
                            </div>
                          ))}
                        </div>
                      ) : (
                        <div style={{ color: '#52c41a' }}>
                          <CheckCircleOutlined /> 语法检查通过
                        </div>
                      )}

                      {analysisResult.validation.warnings.length > 0 && (
                        <div style={{ marginTop: 8 }}>
                          <Text strong>警告:</Text>
                          {analysisResult.validation.warnings.map((warning: string, index: number) => (
                            <div key={index} style={{ color: '#faad14', marginLeft: 8 }}>
                              • {warning}
                            </div>
                          ))}
                        </div>
                      )}
                    </Card>
                  </Col>
                </Row>

                <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
                  <Col span={8}>
                    <Card title="💡 通用建议" size="small">
                      {analysisResult.analysis.suggestions.map((suggestion: string, index: number) => (
                        <div key={index} style={{ marginBottom: 8 }}>
                          <Tag color="blue">{index + 1}</Tag> {suggestion}
                        </div>
                      ))}
                    </Card>
                  </Col>

                  <Col span={8}>
                    <Card title="⚡ 索引优化" size="small">
                      {analysisResult.analysis.indexes.map((indexItem: string, idx: number) => (
                        <div key={idx} style={{ marginBottom: 8 }}>
                          <Tag color="orange">{idx + 1}</Tag> {indexItem}
                        </div>
                      ))}
                    </Card>
                  </Col>

                  <Col span={8}>
                    <Card title="🚀 性能优化" size="small">
                      {analysisResult.analysis.performance_tips.map((tip: string, index: number) => (
                        <div key={index} style={{ marginBottom: 8 }}>
                          <Tag color="red">{index + 1}</Tag> {tip}
                        </div>
                      ))}
                    </Card>
                  </Col>
                </Row>

                {(analysisResult.analysis.security_checks.length > 0 || analysisResult.analysis.best_practices.length > 0) && (
                  <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
                    {analysisResult.analysis.security_checks.length > 0 && (
                      <Col span={12}>
                        <Card title="🔒 安全检查" size="small">
                          {analysisResult.analysis.security_checks.map((check: string, index: number) => (
                            <div key={index} style={{ marginBottom: 8, color: '#fa541c' }}>
                              <AlertOutlined /> {check}
                            </div>
                          ))}
                        </Card>
                      </Col>
                    )}

                    {analysisResult.analysis.best_practices.length > 0 && (
                      <Col span={12}>
                        <Card title="✨ 最佳实践" size="small">
                          {analysisResult.analysis.best_practices.map((practice: string, index: number) => (
                            <div key={index} style={{ marginBottom: 8 }}>
                              <Tag color="purple">{index + 1}</Tag> {practice}
                            </div>
                          ))}
                        </Card>
                      </Col>
                    )}
                  </Row>
                )}
              </div>
            ) : (
              <Empty description="请先点击'AI分析优化'按钮进行分析" />
            )}
          </TabPane>
        </Tabs>
      </Card>

      {/* SQL预览模态框 */}
      <Modal
        title="SQL语句预览"
        open={previewVisible}
        onCancel={() => setPreviewVisible(false)}
        width={800}
        footer={[
          <Button key="copy" icon={<CopyOutlined />} type="primary" onClick={copySQL}>
            复制SQL
          </Button>,
          <Button key="download" icon={<DownloadOutlined />} onClick={downloadSQL}>
            下载文件
          </Button>,
          <Button key="close" onClick={() => setPreviewVisible(false)}>
            关闭
          </Button>
        ]}
      >
        {generatedSQL && (
          <div style={{ background: '#f6f8fa', padding: 16, borderRadius: 6, maxHeight: 400, overflow: 'auto' }}>
            <pre style={{
              margin: 0,
              fontFamily: 'Monaco, Consolas, "Courier New", monospace',
              fontSize: '13px',
              lineHeight: '1.5'
            }}>
              {generatedSQL.sql_statements.join('\n')}
            </pre>
          </div>
        )}
      </Modal>

      {/* AI智能生成模态框 */}
      <Modal
        title={
          <span>
            <RobotOutlined style={{ color: '#722ed1', marginRight: 8 }} />
            AI 智能SQL生成
          </span>
        }
        open={smartGenerateVisible}
        onCancel={() => setSmartGenerateVisible(false)}
        width={600}
        footer={[
          <Button key="cancel" onClick={() => setSmartGenerateVisible(false)}>
            取消
          </Button>,
          <Button
            key="generate"
            type="primary"
            icon={<ThunderboltOutlined />}
            onClick={smartGenerate}
            loading={aiLoading}
            style={{ backgroundColor: '#722ed1', borderColor: '#722ed1' }}
          >
            智能生成
          </Button>
        ]}
      >
        <div style={{ marginBottom: 16 }}>
          <Alert
            message="AI 智能生成功能"
            description="请用自然语言描述您需要设计的系统，AI 将自动分析需求并生成相应的数据库表结构和 SQL 语句。"
            type="info"
            showIcon
          />
        </div>

        <Form layout="vertical">
          <Form.Item label="系统描述" required>
            <TextArea
              rows={6}
              placeholder="例如：我需要一个电商系统，包含用户管理、商品管理、订单管理功能。用户可以注册登录，浏览商品，下单购买。"
              value={naturalDescription}
              onChange={(e) => setNaturalDescription(e.target.value)}
              showCount
              maxLength={500}
            />
          </Form.Item>
        </Form>

        <div style={{ marginTop: 16, padding: 12, background: '#f9f9f9', borderRadius: 6 }}>
          <Text strong style={{ color: '#722ed1' }}>💡 示例描述：</Text>
          <div style={{ marginTop: 8 }}>
            <Tag color="blue">博客系统</Tag> - 用户、文章、评论、分类
          </div>
          <div style={{ marginTop: 4 }}>
            <Tag color="green">商城系统</Tag> - 用户、商品、订单、购物车
          </div>
          <div style={{ marginTop: 4 }}>
            <Tag color="orange">社交系统</Tag> - 用户、动态、好友、消息
          </div>
        </div>
      </Modal>
    </div>
  );
};

export default SQLPage;