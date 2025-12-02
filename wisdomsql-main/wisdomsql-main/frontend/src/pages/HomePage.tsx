import React, { useState } from 'react';
import {
  Card,
  Row,
  Col,
  Typography,
  Button,
  Input,
  Space,
  Divider,
  List,
  Tag,
  message
} from 'antd';
import {
  DatabaseOutlined,
  RobotOutlined,
  CodeOutlined,
  NodeIndexOutlined,
  ThunderboltOutlined,
  ArrowRightOutlined
} from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import styles from './HomePage.module.scss';

const { Title, Paragraph, Text } = Typography;
const { TextArea } = Input;

const HomePage: React.FC = () => {
  const navigate = useNavigate();
  const [userInput, setUserInput] = useState('');
  const [analyzing, setAnalyzing] = useState(false);

  const features = [
    {
      icon: <RobotOutlined className={styles.featureIcon} />,
      title: '🧠 智能需求分析',
      description: '自动解析自然语言需求，提取实体关系和业务规则',
      color: '#1890ff'
    },
    {
      icon: <NodeIndexOutlined className={styles.featureIcon} />,
      title: '📊 E-R 模型生成',
      description: '自动生成实体关系模型和 Mermaid 可视化图表',
      color: '#52c41a'
    },
    {
      icon: <DatabaseOutlined className={styles.featureIcon} />,
      title: '💾 SQL 语句生成',
      description: '生成可直接执行的 MySQL 8.0 建表语句',
      color: '#fa8c16'
    },
    {
      icon: <CodeOutlined className={styles.featureIcon} />,
      title: '🐍 Python 代码生成',
      description: '生成 SQLAlchemy ORM、FastAPI 接口和 Web 界面',
      color: '#722ed1'
    },
    {
      icon: <ThunderboltOutlined className={styles.featureIcon} />,
      title: '⚡ 对话式修改',
      description: '支持"把订单表加入状态字段"等自然语言修改',
      color: '#eb2f96'
    },
    {
      icon: <DatabaseOutlined className={styles.featureIcon} />,
      title: '🔄 流程分析',
      description: '分析业务流程，生成流程型 E-R 模型',
      color: '#13c2c2'
    }
  ];

  const examples = [
    {
      title: '电商系统',
      description: '用户、商品、订单、购物车管理',
      input: '我需要设计一个电商系统，包含用户注册登录、商品展示、购物车、订单管理功能',
      tags: ['用户', '商品', '订单', '购物车']
    },
    {
      title: '学生管理',
      description: '学生、课程、成绩、教师管理',
      input: '设计一个学生管理系统，需要管理学生信息、课程安排、成绩记录和教师信息',
      tags: ['学生', '课程', '成绩', '教师']
    },
    {
      title: '人力资源',
      description: '员工、部门、薪资、考勤管理',
      input: '开发一个人力资源系统，包括员工档案、部门架构、薪资计算和考勤管理',
      tags: ['员工', '部门', '薪资', '考勤']
    },
    {
      title: '库存管理',
      description: '商品、库存、入库、出库管理',
      input: '设计一个库存管理系统，管理商品信息、库存数量、入库记录和出库记录',
      tags: ['商品', '库存', '入库', '出库']
    }
  ];

  const handleQuickStart = async (input: string) => {
    if (!input.trim()) {
      message.warning('请输入您的需求描述');
      return;
    }

    setAnalyzing(true);

    try {
      // 这里可以调用API进行需求分析
      await new Promise(resolve => setTimeout(resolve, 1000)); // 模拟分析

      // 跳转到分析页面
      navigate('/analysis', { state: { userRequirement: input } });
    } catch (error) {
      message.error('分析失败，请重试');
    } finally {
      setAnalyzing(false);
    }
  };

  const handleExampleClick = (example: typeof examples[0]) => {
    setUserInput(example.input);
  };

  const navigateToPage = (path: string) => {
    navigate(path);
  };

  return (
    <div className={styles.homePage}>
      {/* Hero Section */}
      <div className={styles.hero}>
        <div className={styles.heroContent}>
          <Title level={1} className={styles.heroTitle}>
            🧠 WisdomSQL
          </Title>
          <Title level={2} className={styles.heroSubtitle}>
            智能数据库设计助手
          </Title>
          <Paragraph className={styles.heroDescription}>
            基于 AI 的自动化数据库设计与应用原型生成平台
            <br />
            从自然语言需求到完整数据库应用，只需几秒钟
          </Paragraph>

          {/* 快速开始区域 */}
          <Card className={styles.quickStartCard}>
            <Title level={4} style={{ marginBottom: 16 }}>
              🚀 快速开始 - 描述您的需求
            </Title>
            <TextArea
              value={userInput}
              onChange={(e) => setUserInput(e.target.value)}
              placeholder="例如：我需要设计一个电商系统，包含用户、商品、订单管理功能..."
              rows={4}
              style={{ marginBottom: 16 }}
            />
            <Space size="middle">
              <Button
                type="primary"
                size="large"
                icon={<ThunderboltOutlined />}
                loading={analyzing}
                onClick={() => handleQuickStart(userInput)}
              >
                开始分析
              </Button>
              <Button
                size="large"
                onClick={() => setUserInput('')}
              >
                清空
              </Button>
            </Space>
          </Card>
        </div>
      </div>

      {/* 功能特点 */}
      <div className={styles.features}>
        <Title level={2} className={styles.sectionTitle}>
          ✨ 核心功能
        </Title>
        <Row gutter={[24, 24]}>
          {features.map((feature, index) => (
            <Col xs={24} sm={12} lg={8} key={index}>
              <Card
                className={styles.featureCard}
                hoverable
                onClick={() => navigateToPage('/analysis')}
              >
                <div className={styles.featureHeader} style={{ color: feature.color }}>
                  {feature.icon}
                </div>
                <Title level={4} className={styles.featureTitle}>
                  {feature.title}
                </Title>
                <Paragraph className={styles.featureDescription}>
                  {feature.description}
                </Paragraph>
              </Card>
            </Col>
          ))}
        </Row>
      </div>

      <Divider />

      {/* 示例模板 */}
      <div className={styles.examples}>
        <Title level={2} className={styles.sectionTitle}>
          📚 示例模板
        </Title>
        <Row gutter={[16, 16]}>
          {examples.map((example, index) => (
            <Col xs={24} sm={12} lg={6} key={index}>
              <Card
                className={styles.exampleCard}
                hoverable
                onClick={() => handleExampleClick(example)}
              >
                <div className={styles.exampleHeader}>
                  <Title level={4} className={styles.exampleTitle}>
                    {example.title}
                  </Title>
                </div>
                <Paragraph className={styles.exampleDescription}>
                  {example.description}
                </Paragraph>
                <div className={styles.exampleTags}>
                  {example.tags.map(tag => (
                    <Tag key={tag} size="small">{tag}</Tag>
                  ))}
                </div>
                <div className={styles.exampleAction}>
                  <Button type="link" size="small" icon={<ArrowRightOutlined />}>
                    使用此模板
                  </Button>
                </div>
              </Card>
            </Col>
          ))}
        </Row>
      </div>

      {/* 快捷操作 */}
      <div className={styles.quickActions}>
        <Title level={2} className={styles.sectionTitle}>
          🎯 快捷操作
        </Title>
        <List
          grid={{ gutter: 16, xs: 1, sm: 2, md: 3, lg: 3, xl: 3, xxl: 3 }}
          dataSource={[
            {
              title: '新建项目',
              description: '创建一个新的数据库设计项目',
              icon: <DatabaseOutlined />,
              path: '/projects'
            },
            {
              title: 'AI 助手',
              description: '与 AI 对话，获取设计建议',
              icon: <RobotOutlined />,
              path: '/chat'
            },
            {
              title: '查看文档',
              description: '了解如何使用 WisdomSQL',
              icon: <NodeIndexOutlined />,
              path: '/docs'
            }
          ]}
          renderItem={(item) => (
            <List.Item>
              <Card
                size="small"
                hoverable
                onClick={() => navigateToPage(item.path)}
                className={styles.actionCard}
              >
                <Space>
                  <span style={{ fontSize: 20, color: '#1890ff' }}>{item.icon}</span>
                  <div>
                    <div className={styles.actionTitle}>{item.title}</div>
                    <div className={styles.actionDescription}>{item.description}</div>
                  </div>
                </Space>
              </Card>
            </List.Item>
          )}
        />
      </div>
    </div>
  );
};

export default HomePage;