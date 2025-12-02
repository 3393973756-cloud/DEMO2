import React, { useState } from 'react';
import {
  Card,
  Typography,
  Button,
  Table,
  Input,
  Switch,
  Space,
  Tabs,
  Tag,
  Alert,
  message,
  Row,
  Col,
  Divider,
  Empty,
  Spin,
  Collapse,
  Tree,
  Modal,
  Progress
} from 'antd';
import {
  PlayCircleOutlined,
  DownloadOutlined,
  CopyOutlined,
  CodeOutlined,
  SettingOutlined,
  FileTextOutlined,
  DatabaseOutlined,
  ApiOutlined,
  DeploymentUnitOutlined,
  CheckCircleOutlined,
  InfoCircleOutlined
} from '@ant-design/icons';
import { api, API_ENDPOINTS, handleApiError } from '../utils/api';
import styles from './PythonPage.module.scss';

const { Title, Paragraph, Text, Link } = Typography;
const { TextArea } = Input;
const { TabPane } = Tabs;
const { Panel } = Collapse;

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
  indexes: any[];
  foreign_keys: any[];
}

interface DatabaseSchema {
  name: string;
  description: string;
  tables: Table[];
  sql_statements: string[];
}

interface GeneratedCode {
  models: string;
  api: string;
  crud: string;
  web_ui: string;
  main: string;
  requirements: string;
}

interface GenerationOptions {
  include_models: boolean;
  include_api: boolean;
  include_crud: boolean;
  include_web_ui: boolean;
  include_tests: boolean;
  include_docker: boolean;
  framework: string;
  database: string;
}

const PythonPage: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [generatedCode, setGeneratedCode] = useState<GeneratedCode | null>(null);
  const [projectStructure, setProjectStructure] = useState<any>(null);
  const [instructions, setInstructions] = useState<string[]>([]);
  const [activeCodeTab, setActiveCodeTab] = useState('models');
  const [generationProgress, setGenerationProgress] = useState(0);

  // 示例数据
  const [exampleSchema] = useState<DatabaseSchema>({
    name: "blog_system",
    description: "博客系统数据库",
    tables: [
      {
        name: "users",
        comment: "用户表",
        columns: [
          {
            name: "id",
            data_type: "BIGINT",
            nullable: false,
            primary_key: true,
            auto_increment: true,
            comment: "用户ID"
          },
          {
            name: "username",
            data_type: "VARCHAR",
            length: 50,
            nullable: false,
            comment: "用户名"
          },
          {
            name: "email",
            data_type: "VARCHAR",
            length: 100,
            nullable: true,
            comment: "邮箱"
          },
          {
            name: "created_at",
            data_type: "DATETIME",
            nullable: false,
            comment: "创建时间"
          }
        ],
        indexes: [],
        foreign_keys: []
      },
      {
        name: "posts",
        comment: "文章表",
        columns: [
          {
            name: "id",
            data_type: "BIGINT",
            nullable: false,
            primary_key: true,
            auto_increment: true,
            comment: "文章ID"
          },
          {
            name: "title",
            data_type: "VARCHAR",
            length: 200,
            nullable: false,
            comment: "标题"
          },
          {
            name: "content",
            data_type: "TEXT",
            nullable: true,
            comment: "内容"
          },
          {
            name: "user_id",
            data_type: "BIGINT",
            nullable: false,
            comment: "用户ID"
          },
          {
            name: "created_at",
            data_type: "DATETIME",
            nullable: false,
            comment: "创建时间"
          }
        ],
        indexes: [],
        foreign_keys: []
      }
    ],
    sql_statements: []
  });

  const [options, setOptions] = useState<GenerationOptions>({
    include_models: true,
    include_api: true,
    include_crud: true,
    include_web_ui: true,
    include_tests: false,
    include_docker: false,
    framework: "fastapi",
    database: "mysql"
  });

  const [customSchema, setCustomSchema] = useState<DatabaseSchema>(exampleSchema);

  // 代码文件映射
  const codeFiles = [
    {
      key: 'models',
      title: 'SQLAlchemy 模型',
      icon: <DatabaseOutlined />,
      description: '数据库模型定义文件'
    },
    {
      key: 'api',
      title: 'API 路由',
      icon: <ApiOutlined />,
      description: 'FastAPI 路由定义'
    },
    {
      key: 'crud',
      title: 'CRUD 操作',
      icon: <DeploymentUnitOutlined />,
      description: '数据库操作封装'
    },
    {
      key: 'main',
      title: '主程序',
      icon: <CodeOutlined />,
      description: '应用入口文件'
    },
    {
      key: 'requirements',
      title: '依赖文件',
      icon: <FileTextOutlined />,
      description: 'Python 依赖包列表'
    }
  ];

  // 生成Python代码
  const generatePythonCode = async () => {
    setLoading(true);
    setGenerationProgress(0);

    try {
      // 模拟进度更新
      const progressInterval = setInterval(() => {
        setGenerationProgress(prev => {
          if (prev >= 90) {
            clearInterval(progressInterval);
            return 90;
          }
          return prev + 10;
        });
      }, 200);

      const response = await api.post(API_ENDPOINTS.PYTHON.GENERATE, {
        database_schema: customSchema,
        options: options
      });

      clearInterval(progressInterval);
      setGenerationProgress(100);

      const data = await response.json();

      if (data.success) {
        setGeneratedCode(data.code);
        setProjectStructure(data.structure);
        setInstructions(data.instructions);
        message.success('Python 代码生成成功！');
      } else {
        message.error('代码生成失败');
      }
    } catch (error) {
      console.error('生成Python代码时出错:', error);
      message.error('网络错误，请检查后端服务');
    } finally {
      setLoading(false);
      setTimeout(() => setGenerationProgress(0), 1000);
    }
  };

  // 复制代码到剪贴板
  const copyCode = async (code: string, type: string) => {
    try {
      await navigator.clipboard.writeText(code);
      message.success(`${type} 代码已复制到剪贴板`);
    } catch (error) {
      message.error('复制失败');
    }
  };

  // 下载代码文件
  const downloadCode = (code: string, filename: string) => {
    const blob = new Blob([code], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    message.success(`${filename} 下载成功`);
  };

  // 下载完整项目
  const downloadProject = () => {
    if (!generatedCode) return;

    const files = [
      { name: 'app/models.py', content: generatedCode.models },
      { name: 'app/api/routes.py', content: generatedCode.api },
      { name: 'app/crud.py', content: generatedCode.crud },
      { name: 'main.py', content: generatedCode.main },
      { name: 'requirements.txt', content: generatedCode.requirements }
    ];

    files.forEach(file => {
      downloadCode(file.content, file.name);
    });
  };

  // 渲染表格
  const renderTable = (table: Table) => (
    <Card size="small" style={{ marginBottom: 16 }}>
      <div style={{ display: 'flex', alignItems: 'center', marginBottom: 12 }}>
        <DatabaseOutlined style={{ marginRight: 8, color: '#1890ff' }} />
        <Text strong>{table.name}</Text>
        {table.comment && <Tag color="blue" style={{ marginLeft: 8 }}>{table.comment}</Tag>}
      </div>

      <Table
        size="small"
        dataSource={table.columns}
        pagination={false}
        rowKey="name"
        columns={[
          {
            title: '字段名',
            dataIndex: 'name',
            key: 'name',
            render: (text: string, record: Column) => (
              <Space>
                <Text>{text}</Text>
                {record.primary_key && <Tag color="gold">主键</Tag>}
                {record.auto_increment && <Tag color="green">自增</Tag>}
              </Space>
            )
          },
          {
            title: '类型',
            dataIndex: 'data_type',
            key: 'data_type',
            render: (text: string, record: Column) => (
              <Text code>{text}{record.length ? `(${record.length})` : ''}</Text>
            )
          },
          {
            title: '属性',
            key: 'attributes',
            render: (record: Column) => (
              <Space>
                {record.nullable && <Tag color="default">可空</Tag>}
                {record.default && <Tag color="purple">默认值</Tag>}
              </Space>
            )
          },
          {
            title: '注释',
            dataIndex: 'comment',
            key: 'comment',
            render: (text: string) => text ? <Text type="secondary">{text}</Text> : '-'
          }
        ]}
      />
    </Card>
  );

  return (
    <div className={styles.pythonPage}>
      <Row gutter={[24, 24]}>
        {/* 左侧：配置面板 */}
        <Col span={8}>
          <Card title={<><SettingOutlined /> 配置选项</>} size="small">
            <Space direction="vertical" style={{ width: '100%' }}>
              <div>
                <Text strong>生成组件</Text>
                <div style={{ marginTop: 8 }}>
                  <Space direction="vertical" style={{ width: '100%' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                      <span>SQLAlchemy 模型</span>
                      <Switch
                        checked={options.include_models}
                        onChange={(checked) => setOptions({...options, include_models: checked})}
                        size="small"
                      />
                    </div>
                    <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                      <span>API 路由</span>
                      <Switch
                        checked={options.include_api}
                        onChange={(checked) => setOptions({...options, include_api: checked})}
                        size="small"
                      />
                    </div>
                    <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                      <span>CRUD 操作</span>
                      <Switch
                        checked={options.include_crud}
                        onChange={(checked) => setOptions({...options, include_crud: checked})}
                        size="small"
                      />
                    </div>
                    <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                      <span>Web UI</span>
                      <Switch
                        checked={options.include_web_ui}
                        onChange={(checked) => setOptions({...options, include_web_ui: checked})}
                        size="small"
                      />
                    </div>
                  </Space>
                </div>
              </div>

              <Divider />

              <div>
                <Text strong>数据库结构预览</Text>
                <div style={{ marginTop: 8, maxHeight: 400, overflowY: 'auto' }}>
                  {customSchema.tables.map(table => renderTable(table))}
                </div>
              </div>

              <Button
                type="primary"
                icon={<PlayCircleOutlined />}
                onClick={generatePythonCode}
                loading={loading}
                block
                size="large"
              >
                {loading ? '生成中...' : '生成 Python 代码'}
              </Button>

              {loading && (
                <Progress percent={generationProgress} size="small" style={{ marginTop: 8 }} />
              )}
            </Space>
          </Card>
        </Col>

        {/* 右侧：代码展示 */}
        <Col span={16}>
          {generatedCode ? (
            <Card
              title={<><CodeOutlined /> 生成的代码</>}
              extra={
                <Space>
                  <Button
                    icon={<DownloadOutlined />}
                    onClick={downloadProject}
                    type="primary"
                    size="small"
                  >
                    下载项目
                  </Button>
                </Space>
              }
            >
              <Tabs activeKey={activeCodeTab} onChange={setActiveCodeTab}>
                {codeFiles.map(file => (
                  <TabPane
                    tab={
                      <span>
                        {file.icon}
                        {file.title}
                      </span>
                    }
                    key={file.key}
                  >
                    <div style={{ marginBottom: 12 }}>
                      <Text type="secondary">{file.description}</Text>
                      <div style={{ float: 'right' }}>
                        <Space>
                          <Button
                            size="small"
                            icon={<CopyOutlined />}
                            onClick={() => copyCode(generatedCode[file.key as keyof GeneratedCode], file.title)}
                          >
                            复制代码
                          </Button>
                          <Button
                            size="small"
                            icon={<DownloadOutlined />}
                            onClick={() => downloadCode(generatedCode[file.key as keyof GeneratedCode], `${file.key}.py`)}
                          >
                            下载文件
                          </Button>
                        </Space>
                      </div>
                    </div>

                    <div className={styles.codeContainer}>
                      <pre>
                        <code>{generatedCode[file.key as keyof GeneratedCode]}</code>
                      </pre>
                    </div>
                  </TabPane>
                ))}
              </Tabs>

              <Divider />

              {/* 项目结构 */}
              {projectStructure && (
                <Collapse ghost>
                  <Panel header="项目结构" key="structure">
                    <pre style={{ background: '#f5f5f5', padding: 12, borderRadius: 6 }}>
                      {JSON.stringify(projectStructure, null, 2)}
                    </pre>
                  </Panel>

                  <Panel header="运行说明" key="instructions">
                    <div>
                      {instructions.map((instruction, index) => (
                        <div key={index} style={{ marginBottom: 8 }}>
                          <Text>{instruction}</Text>
                        </div>
                      ))}
                    </div>
                  </Panel>
                </Collapse>
              )}
            </Card>
          ) : (
            <Card>
              <Empty
                image={Empty.PRESENTED_IMAGE_SIMPLE}
                description={
                  <div>
                    <Text type="secondary">配置生成选项并点击"生成 Python 代码"开始</Text>
                    <div style={{ marginTop: 16 }}>
                      <Alert
                        message="功能说明"
                        description={
                          <ul>
                            <li>基于数据库结构生成完整的 Python Web 应用</li>
                            <li>支持 FastAPI 框架和 SQLAlchemy ORM</li>
                            <li>自动生成 CRUD 操作和 API 接口</li>
                            <li>包含项目文件结构和运行说明</li>
                          </ul>
                        }
                        type="info"
                        showIcon
                      />
                    </div>
                  </div>
                }
              />
            </Card>
          )}
        </Col>
      </Row>
    </div>
  );
};

export default PythonPage;