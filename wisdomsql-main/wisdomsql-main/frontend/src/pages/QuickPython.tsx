import React, { useState } from 'react';
import {
  Card,
  Typography,
  Button,
  Input,
  Select,
  message,
  Spin,
  Alert,
  Space,
  Divider,
  Row,
  Col,
  Tabs,
  Empty
} from 'antd';
import {
  PlayCircleOutlined,
  DownloadOutlined,
  CodeOutlined,
  CopyOutlined
} from '@ant-design/icons';
import styles from './QuickPython.module.scss';

const { Title, Paragraph, Text } = Typography;
const { TextArea } = Input;
const { Option } = Select;

interface CodeFile {
  name: string;
  content: string;
  language: string;
}

interface PythonProject {
  name: string;
  description: string;
  files: CodeFile[];
}

const QuickPython: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [projectName, setProjectName] = useState('my_project');
  const [projectType, setProjectType] = useState('web');
  const [generatedProject, setGeneratedProject] = useState<PythonProject | null>(null);
  const [activeTab, setActiveTab] = useState('input');

  const projectTypes = [
    { value: 'web', label: 'Web应用', description: 'FastAPI + SQLAlchemy' },
    { value: 'api', label: 'API服务', description: 'REST API接口' },
    { value: 'cli', label: '命令行工具', description: '命令行应用' },
    { value: 'data', label: '数据处理', description: '数据分析脚本' }
  ];

  const generatePythonCode = async () => {
    setLoading(true);
    try {
      // 简化的代码生成逻辑
      const files: CodeFile[] = [];

      // main.py - 主文件
      let mainContent = '';
      if (projectType === 'web') {
        mainContent = `from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(title="${projectName}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "欢迎使用 ${projectName}"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)`;
      } else if (projectType === 'api') {
        mainContent = `from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn

app = FastAPI(title="${projectName}")

class HealthCheck(BaseModel):
    status: str
    message: str

@app.get("/health", response_model=HealthCheck)
async def health_check():
    return HealthCheck(status="ok", message="Service is running")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)`;
      } else {
        mainContent = `#!/usr/bin/env python3
"""
${projectName} - 命令行工具
"""

import argparse
import sys

def main():
    parser = argparse.ArgumentParser(description='${projectName}')
    parser.add_argument('--version', action='version', version='1.0.0')
    args = parser.parse_args()

    print("欢迎使用 ${projectName}")
    print("版本: 1.0.0")

if __name__ == "__main__":
    main()`;
      }

      files.push({
        name: 'main.py',
        content: mainContent,
        language: 'python'
      });

      // requirements.txt - 依赖文件
      let requirementsContent = '';
      if (projectType === 'web' || projectType === 'api') {
        requirementsContent = `fastapi>=0.104.1
uvicorn[standard]>=0.24.0
pydantic>=2.5.0
sqlalchemy>=2.0.23
pymysql>=1.1.0
python-multipart>=0.0.6`;
      } else if (projectType === 'data') {
        requirementsContent = `pandas>=2.0.0
numpy>=1.24.0
matplotlib>=3.5.0
seaborn>=0.12.0
jupyter>=1.0.0`;
      } else {
        requirementsContent = `requests>=2.28.0
click>=8.0.0
colorama>=0.4.4`;
      }

      files.push({
        name: 'requirements.txt',
        content: requirementsContent,
        language: 'text'
      });

      // .gitignore
      files.push({
        name: '.gitignore',
        content: `__pycache__/
*.pyc
*.pyo
*.pyd
.env
.venv/
*.log`,
        language: 'text'
      });

      // README.md
      files.push({
        name: 'README.md',
        content: `# ${projectName}

## 项目描述
这是使用 WisdomSQL 生成的Python项目。

## 功能特点
- ${projectTypes.find(t => t.value === projectType)?.description || 'Python应用'}
- 生产级代码质量
- 现代化技术栈

## 快速开始
\`\`\bash
# 安装依赖
pip install -r requirements.txt

# 运行项目
python main.py
\`\`\`

## 项目结构
- \`main.py\` - 主程序文件
- \`requirements.txt\` - 依赖包列表
- \`README.md\` - 项目说明文档

## 技术支持
如有问题，请查看WisdomSQL项目文档。`,
        language: 'text'
      });

      setGeneratedProject({
        name: projectName,
        description: projectTypes.find(t => t.value === projectType)?.description || '',
        files: files
      });

      setActiveTab('preview');
      message.success('✅ Python项目生成成功！');

    } catch (error) {
      console.error('生成失败:', error);
      message.error('❌ 生成失败，请检查配置');
    } finally {
      setLoading(false);
    }
  };

  const copyCode = async (content: string) => {
    try {
      await navigator.clipboard.writeText(content);
      message.success('✅ 代码已复制到剪贴板');
    } catch (error) {
      message.error('❌ 复制失败');
    }
  };

  const downloadProject = () => {
    if (!generatedProject) return;

    const projectContent = generatedProject.files.map(file => {
      return `文件: ${file.name}\n${'='.repeat(50)}\n${file.content}\n\n`;
    }).join('\n' + '='.repeat(80) + '\n');

    const blob = new Blob([projectContent], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${generatedProject.name}.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    message.success('✅ 项目已下载');
  };

  const getFileIcon = (language: string) => {
    const icons = {
      python: '🐍',
      text: '📄',
      'default': '📄'
    };
    return icons[language] || icons['default'];
  };

  return (
    <div className={styles.quickPython}>
      <Card>
        <Title level={2}>
          <CodeOutlined /> 快速Python代码生成器
        </Title>
        <Paragraph>
          快速生成生产级Python项目代码，包含完整的文件结构和最佳实践。
        </Paragraph>

        <div className={styles.quickStart}>
          <Alert
            message="⚡ 立即可用！输入项目名称，选择项目类型，一键生成完整项目"
            type="info"
            showIcon
          />
        </div>

        {/* 项目配置 */}
        <div className={styles.configSection}>
          <Row gutter={16}>
            <Col span={8}>
              <Input
                placeholder="项目名称"
                value={projectName}
                onChange={(e) => setProjectName(e.target.value)}
                prefix={<CodeOutlined />}
                size="large"
              />
            </Col>
            <Col span={8}>
              <Select
                placeholder="项目类型"
                value={projectType}
                onChange={(value) => setProjectType(value)}
                style={{ width: '100%' }}
                size="large"
              >
                {projectTypes.map(type => (
                  <Option key={type.value} value={type.value}>
                    <span>{type.label}</span>
                    <span style={{ color: '#888', fontSize: 12, marginLeft: 8 }}>
                      {type.description}
                    </span>
                  </Option>
                ))}
              </Select>
            </Col>
            <Col span={8}>
              <Button
                type="primary"
                icon={<PlayCircleOutlined />}
                onClick={generatePythonCode}
                loading={loading}
                size="large"
                disabled={!projectName.trim()}
                block
              >
                生成Python代码
              </Button>
            </Col>
          </Row>
        </div>

        <Tabs activeKey={activeTab} onChange={setActiveTab}>
          <Tabs.TabPane tab="输入配置" key="input">
            <div className={styles.inputSection}>
              <Row gutter={16}>
                <Col span={12}>
                  <Alert
                    message="💡 提示"
                    description="输入项目名称和选择项目类型，系统会自动生成相应的Python项目结构。"
                    type="info"
                    showIcon
                  />
                </Col>
              </Row>

              <Row gutter={16} style={{ marginTop: 16 }}>
                <Col span={12}>
                  <Title level={4}>项目模板说明</Title>
                  {projectTypes.map(type => (
                    <Card key={type.value} style={{ marginBottom: 16 }}>
                      <Row>
                        <Col span={6}>
                          <strong>{type.label}</strong>
                        </Col>
                        <Col span={18}>
                          <Text type="secondary">{type.description}</Text>
                        </Col>
                      </Row>
                    </Card>
                  ))}
                </Col>
              </Row>
            </div>
          </Tabs.TabPane>

          <Tabs.TabPane tab="代码预览" key="preview" disabled={!generatedProject}>
            {generatedProject ? (
              <div className={styles.previewSection}>
                <Row gutter={16}>
                  <Col span={12}>
                    <Alert
                      message="✅ 项目生成成功"
                      description={`包含 ${generatedProject.files.length} 个文件`}
                      type="success"
                      showIcon
                    />
                  </Col>
                </Row>

                <Row gutter={[16, 16]}>
                  <Col span={12}>
                    <div className={styles.fileList}>
                      {generatedProject.files.map((file, index) => (
                        <Card key={index} size="small" style={{ marginBottom: 8 }}>
                          <div className={styles.fileHeader}>
                            <span className={styles.fileIcon}>
                              {getFileIcon(file.language)}
                            </span>
                            <span className={styles.fileName}>{file.name}</span>
                          </div>
                          <div className={styles.fileActions}>
                            <Button
                              type="text"
                              size="small"
                              icon={<CopyOutlined />}
                              onClick={() => copyCode(file.content)}
                            >
                              复制
                            </Button>
                          </div>
                          <div className={styles.fileContent}>
                            <pre style={{
                              background: '#f6f8fa',
                              padding: '8px',
                              margin: 0,
                              borderRadius: '4px',
                              fontSize: '12px',
                              overflow: 'auto',
                              maxHeight: '200px'
                            }}>
                              {file.content}
                            </pre>
                          </div>
                        </Card>
                      ))}
                    </div>
                  </Col>
                </Row>

                <Row style={{ marginTop: 16 }}>
                  <Col span={12} style={{ textAlign: 'center' }}>
                    <Space>
                      <Button
                        type="primary"
                        icon={<DownloadOutlined />}
                        onClick={downloadProject}
                        size="large"
                      >
                        下载项目
                      </Button>
                      <Button
                        icon={<CopyOutlined />}
                        onClick={() => {
                          const allContent = generatedProject.files
                            .map(f => f.content)
                            .join('\n\n' + '='.repeat(50) + '\n');
                          copyCode(allContent);
                        }}
                        size="large"
                      >
                        复制所有代码
                      </Button>
                    </Space>
                  </Col>
                </Row>
              </div>
            ) : (
              <Empty description="请先输入项目配置并生成代码" />
            )}
          </Tabs.TabPane>
        </Tabs>
      </Card>
    </div>
  );
};

export default QuickPython;