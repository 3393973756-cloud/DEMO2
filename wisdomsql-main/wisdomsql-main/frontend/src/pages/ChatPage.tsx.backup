import React, { useState, useEffect, useRef } from 'react';
import {
  Card,
  Typography,
  Input,
  Button,
  Space,
  Avatar,
  Tag,
  Divider,
  message,
  Row,
  Col,
  List,
  Tooltip,
  Modal,
  Progress,
  Empty,
  Skeleton,
  FloatButton
} from 'antd';
import {
  SendOutlined,
  UserOutlined,
  RobotOutlined,
  ClearOutlined,
  SaveOutlined,
  HistoryOutlined,
  BulbOutlined,
  ThunderboltOutlined,
  MessageOutlined,
  PlusOutlined,
  DeleteOutlined,
  ExclamationCircleOutlined,
  LoadingOutlined,
  CopyOutlined,
  DownloadOutlined,
  QuestionCircleOutlined
} from '@ant-design/icons';
import { api, API_ENDPOINTS, replaceUrlParams, handleApiError } from '../utils/api';
import styles from './ChatPage.module.scss';

const { Title, Paragraph, Text } = Typography;
const { TextArea } = Input;

interface ChatMessage {
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp?: string;
  suggestions?: string[];
  actions?: Array<{
    type: string;
    label: string;
    description: string;
  }>;
}

interface ChatSession {
  session_id: string;
  project_id: string;
  messages: ChatMessage[];
  created_at: string;
  updated_at: string;
}

const ChatPage: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [sessionId, setSessionId] = useState<string>('');
  const [sessions, setSessions] = useState<ChatSession[]>([]);
  const [currentProject, setCurrentProject] = useState<string>('');
  const [isTyping, setIsTyping] = useState(false);
  const [showExamples, setShowExamples] = useState(false);

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<any>(null);

  // 示例对话模板
  const examplePrompts = [
    {
      title: "电商系统设计",
      description: "帮我设计一个完整的电商系统数据库",
      prompt: "我想设计一个电商系统，包含用户管理、商品管理、订单处理等功能"
    },
    {
      title: "学生管理系统",
      description: "创建学校学生管理数据库",
      prompt: "需要一个学生管理系统，包含学生信息、课程管理、成绩记录等模块"
    },
    {
      title: "博客平台",
      description: "设计博客文章发布平台",
      prompt: "我想创建一个博客平台，支持用户发布文章、评论互动、分类管理等功能"
    },
    {
      title: "库存管理",
      description: "企业库存管理系统",
      prompt: "需要一个库存管理系统，管理商品库存、入库出库记录、供应商信息等"
    }
  ];

  // 快速操作模板
  const quickActions = [
    {
      type: 'analyze',
      label: '需求分析',
      icon: '📊',
      description: '分析业务需求并提取关键信息'
    },
    {
      type: 'design',
      label: '数据库设计',
      icon: '🏗️',
      description: '设计数据库表结构和关系'
    },
    {
      type: 'generate_sql',
      label: 'SQL生成',
      icon: '💾',
      description: '生成完整的建表SQL语句'
    },
    {
      type: 'generate_code',
      label: '代码生成',
      icon: '🐍',
      description: '生成Python应用代码'
    },
    {
      type: 'optimize',
      label: '性能优化',
      icon: '⚡',
      description: '提供数据库优化建议'
    },
    {
      type: 'modify',
      label: '修改迭代',
      icon: '🔄',
      description: '修改和优化现有设计'
    }
  ];

  // 初始化聊天会话
  useEffect(() => {
    startNewChat();
  }, []);

  // 自动滚动到底部
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const startNewChat = async () => {
    try {
      setLoading(true);
      const projectId = `project_${Date.now()}`;

      const response = await api.post(API_ENDPOINTS.CHAT.START, undefined, { project_id: projectId });
      const data = await response.json();

      if (response.ok) {
        setSessionId(data.session_id);
        setCurrentProject(data.project_id);
        setMessages([{
          role: 'system',
          content: data.welcome_message,
          timestamp: new Date().toISOString()
        }]);
      } else {
        message.error('启动聊天会话失败');
      }
    } catch (error) {
      console.error('启动聊天会话失败:', error);
      message.error(handleApiError(error));
    } finally {
      setLoading(false);
    }
  };

  const sendMessage = async (message: string) => {
    if (!message.trim() || !sessionId || loading) return;

    const userMessage: ChatMessage = {
      role: 'user',
      content: message.trim(),
      timestamp: new Date().toISOString()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setLoading(true);
    setIsTyping(true);

    try {
      const messageUrl = replaceUrlParams(API_ENDPOINTS.CHAT.MESSAGE, { sessionId });
      const response = await api.post(messageUrl, undefined, { message: message });
      const data = await response.json();

      if (response.ok) {
        const assistantMessage: ChatMessage = {
          role: 'assistant',
          content: data.message,
          timestamp: new Date().toISOString(),
          suggestions: data.suggestions,
          actions: data.actions || []
        };

        setMessages(prev => [...prev, assistantMessage]);
      } else {
        message.error('发送消息失败');
      }
    } catch (error) {
      console.error('发送消息失败:', error);
      message.error(handleApiError(error));
    } finally {
      setLoading(false);
      setIsTyping(false);
      inputRef.current?.focus();
    }
  };

  const handleQuickAction = (action: any) => {
    const actionPrompts = {
      analyze: "请帮我分析我的业务需求",
      design: "我想设计一个数据库表结构",
      generate_sql: "请为我生成建表SQL语句",
      generate_code: "请生成Python应用代码",
      optimize: "请分析我的数据库设计并提供优化建议",
      modify: "我想要修改现有的数据库设计"
    };

    const prompt = actionPrompts[action.type] || action.description;
    sendMessage(prompt);
  };

  const handleExamplePrompt = (prompt: string) => {
    setShowExamples(false);
    sendMessage(prompt);
  };

  const copyMessage = (content: string) => {
    navigator.clipboard.writeText(content).then(() => {
      message.success('内容已复制到剪贴板');
    }).catch(() => {
      message.error('复制失败');
    });
  };

  const clearChat = () => {
    Modal.confirm({
      title: '清空对话',
      content: '确定要清空当前对话记录吗？',
      onOk: () => {
        setMessages([{
          role: 'system',
          content: '对话已清空，您可以重新开始对话。',
          timestamp: new Date().toISOString()
        }]);
        message.success('对话已清空');
      }
    });
  };

  const saveChat = () => {
    const chatContent = messages.map(msg =>
      `[${msg.role}] ${msg.content}`
    ).join('\n\n');

    const blob = new Blob([chatContent], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `chat_${new Date().toISOString().split('T')[0]}.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    message.success('对话记录已保存');
  };

  const renderMessage = (message: ChatMessage, index: number) => {
    const isUser = message.role === 'user';
    const isSystem = message.role === 'system';

    return (
      <div
        key={index}
        className={`${styles.message} ${isUser ? styles.userMessage : isSystem ? styles.systemMessage : styles.assistantMessage}`}
      >
        <div className={styles.messageHeader}>
          <Avatar
            size="small"
            icon={isUser ? <UserOutlined /> : isSystem ? <BulbOutlined /> : <RobotOutlined />}
            style={{
              backgroundColor: isUser ? '#1890ff' : isSystem ? '#52c41a' : '#722ed1'
            }}
          />
          <Text strong className={styles.messageRole}>
            {isUser ? '您' : isSystem ? '系统' : 'AI 助手'}
          </Text>
          <Text type="secondary" className={styles.messageTime}>
            {message.timestamp && new Date(message.timestamp).toLocaleTimeString()}
          </Text>
          {!isSystem && !isUser && (
            <div className={styles.messageActions}>
              <Tooltip title="复制消息">
                <Button
                  type="text"
                  size="small"
                  icon={<CopyOutlined />}
                  onClick={() => copyMessage(message.content)}
                />
              </Tooltip>
            </div>
          )}
        </div>

        <div className={styles.messageContent}>
          <div className={styles.messageText}>
            {message.content.split('\n').map((line, i) => (
              <div key={i}>{line || '\u00A0'}</div>
            ))}
          </div>

          {message.suggestions && message.suggestions.length > 0 && (
            <div className={styles.messageSuggestions}>
              <Divider orientation="left" plain>
                <Text type="secondary">建议操作</Text>
              </Divider>
              <Space wrap>
                {message.suggestions.map((suggestion, idx) => (
                  <Tag
                    key={idx}
                    color="blue"
                    className={styles.suggestionTag}
                    onClick={() => sendMessage(suggestion)}
                  >
                    {suggestion}
                  </Tag>
                ))}
              </Space>
            </div>
          )}

          {message.actions && message.actions.length > 0 && (
            <div className={styles.messageActions}>
              <Divider orientation="left" plain>
                <Text type="secondary">快速操作</Text>
              </Divider>
              <Row gutter={[8, 8]}>
                {message.actions.map((action, idx) => (
                  <Col key={idx} span={12}>
                    <Button
                      type="default"
                      size="small"
                      block
                      onClick={() => handleQuickAction(action)}
                      title={action.description}
                    >
                      {action.label}
                    </Button>
                  </Col>
                ))}
              </Row>
            </div>
          )}
        </div>
      </div>
    );
  };

  return (
    <div className={styles.chatPage}>
      <div className={styles.chatContainer}>
        {/* 头部 */}
        <Card className={styles.chatHeader}>
          <Row justify="space-between" align="middle">
            <Col>
              <div className={styles.headerTitle}>
                <RobotOutlined className={styles.headerIcon} />
                <Title level={3} style={{ margin: 0 }}>💬 WisdomSQL 智能助手</Title>
              </div>
            </Col>
            <Col>
              <Space>
                <Tooltip title="查看示例">
                  <Button
                    icon={<QuestionCircleOutlined />}
                    onClick={() => setShowExamples(true)}
                  >
                    示例
                  </Button>
                </Tooltip>
                <Tooltip title="清空对话">
                  <Button
                    icon={<ClearOutlined />}
                    onClick={clearChat}
                  >
                    清空
                  </Button>
                </Tooltip>
                <Tooltip title="保存对话">
                  <Button
                    icon={<SaveOutlined />}
                    onClick={saveChat}
                  >
                    保存
                  </Button>
                </Tooltip>
                <Button
                  type="primary"
                  icon={<MessageOutlined />}
                  onClick={startNewChat}
                >
                  新建对话
                </Button>
              </Space>
            </Col>
          </Row>
        </Card>

        {/* 快速操作 */}
        <Card className={styles.quickActions}>
          <Text strong>快速操作：</Text>
          <Space wrap className={styles.actionButtons}>
            {quickActions.map((action, index) => (
              <Button
                key={index}
                size="small"
                onClick={() => handleQuickAction(action)}
                title={action.description}
              >
                {action.icon} {action.label}
              </Button>
            ))}
          </Space>
        </Card>

        {/* 消息区域 */}
        <Card className={styles.messagesContainer}>
          {loading && messages.length === 0 ? (
            <Skeleton active paragraph={{ rows: 3 }} />
          ) : messages.length === 0 ? (
            <Empty
              description="开始对话吧！"
              image={Empty.PRESENTED_IMAGE_SIMPLE}
            />
          ) : (
            <div className={styles.messagesList}>
              {messages.map((message, index) => renderMessage(message, index))}
              {isTyping && (
                <div className={`${styles.message} ${styles.assistantMessage}`}>
                  <div className={styles.messageHeader}>
                    <Avatar size="small" icon={<RobotOutlined />} style={{ backgroundColor: '#722ed1' }} />
                    <Text strong>AI 助手</Text>
                    <Text type="secondary">正在输入...</Text>
                  </div>
                  <div className={styles.typingIndicator}>
                    <div className={styles.typingDot}></div>
                    <div className={styles.typingDot}></div>
                    <div className={styles.typingDot}></div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>
          )}
        </Card>

        {/* 输入区域 */}
        <Card className={styles.inputContainer}>
          <div className={styles.inputArea}>
            <TextArea
              ref={inputRef}
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              placeholder="请输入您的需求或问题... (Shift+Enter 换行，Enter 发送)"
              autoSize={{ minRows: 2, maxRows: 6 }}
              onPressEnter={(e) => {
                if (!e.shiftKey) {
                  e.preventDefault();
                  sendMessage(inputValue);
                }
              }}
              disabled={loading}
            />
            <div className={styles.inputActions}>
              <Space>
                <Text type="secondary" className={styles.inputHint}>
                  按 Enter 发送，Shift+Enter 换行
                </Text>
                <Button
                  type="primary"
                  icon={<SendOutlined />}
                  onClick={() => sendMessage(inputValue)}
                  loading={loading}
                  disabled={!inputValue.trim()}
                >
                  发送
                </Button>
              </Space>
            </div>
          </div>
        </Card>
      </div>

      {/* 示例对话框 */}
      <Modal
        title="示例对话模板"
        open={showExamples}
        onCancel={() => setShowExamples(false)}
        footer={null}
        width={600}
      >
        <div className={styles.examplesContainer}>
          <Paragraph>
            选择一个示例开始对话，或者直接描述您的需求：
          </Paragraph>
          <List
            dataSource={examplePrompts}
            renderItem={(item) => (
              <List.Item
                className={styles.exampleItem}
                onClick={() => handleExamplePrompt(item.prompt)}
              >
                <List.Item.Meta
                  avatar={<Avatar icon={<BulbOutlined />} />}
                  title={item.title}
                  description={
                    <div>
                      <Text>{item.description}</Text>
                      <br />
                      <Text code className={styles.examplePrompt}>{item.prompt}</Text>
                    </div>
                  }
                />
              </List.Item>
            )}
          />
        </div>
      </Modal>

      {/* 浮动帮助按钮 */}
      <FloatButton.Group
        trigger="hover"
        type="primary"
        style={{ right: 24, bottom: 24 }}
        icon={<QuestionCircleOutlined />}
        tooltip="帮助"
      >
        <FloatButton
          tooltip="查看使用指南"
          icon={<BulbOutlined />}
          onClick={() => setShowExamples(true)}
        />
        <FloatButton
          tooltip="清空对话"
          icon={<ClearOutlined />}
          onClick={clearChat}
        />
      </FloatButton.Group>
    </div>
  );
};

export default ChatPage;