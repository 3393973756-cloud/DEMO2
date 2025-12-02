import React, { useState } from 'react';
import {
  Card,
  Input,
  Button,
  Space,
  Avatar,
  Divider,
  message,
  List,
  Typography,
  Spin,
  Tag
} from 'antd';
import {
  SendOutlined,
  RobotOutlined,
  UserOutlined,
  BulbOutlined
} from '@ant-design/icons';
import { api, API_ENDPOINTS } from '../utils/api';

const { Title, Text } = Typography;
const { TextArea } = Input;

interface AIMessage {
  role: 'user' | 'assistant';
  content: string;
  suggestions?: string[];
}

const SimpleAIChat: React.FC = () => {
  const [messages, setMessages] = useState<AIMessage[]>([
    {
      role: 'assistant',
      content: '🤖 您好！我是您的智能技术助手！我可以帮您：\n\n• 📚 学习指导 - 编程、数据库、架构等\n• 🗄️ 数据库专家 - 设计、优化、SQL\n• 🐍 编程助手 - Python、调试、优化\n• 🏗️ 架构设计 - 系统规划、技术选型\n• 💡 问题解决 - 技术难题、最佳实践\n\n请告诉我您需要什么帮助！',
      suggestions: ['帮我学习Python', '设计一个数据库', '优化代码性能', '系统架构建议']
    }
  ]);
  const [inputValue, setInputValue] = useState('');
  const [loading, setLoading] = useState(false);

  const sendMessage = async () => {
    if (!inputValue.trim() || loading) return;

    const userMessage: AIMessage = {
      role: 'user',
      content: inputValue.trim()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setLoading(true);

    // 尝试调用后端AI服务，如果失败则使用本地智能回复
    try {
      const response = await fetch('/api/ai-assistant/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: userMessage.content,
          session_id: 'default'
        })
      });

      if (response.ok) {
        const data = await response.json();
        const aiMessage: AIMessage = {
          role: 'assistant',
          content: data.response,
          suggestions: data.suggestions || generateContextualSuggestions(userMessage.content)
        };
        setMessages(prev => [...prev, aiMessage]);
      } else {
        throw new Error('Backend not available');
      }
    } catch (error) {
      // 后端不可用时的增强本地智能回复
      const intelligentResponse = generateIntelligentResponse(userMessage.content, messages);
      const aiMessage: AIMessage = {
        role: 'assistant',
        content: intelligentResponse.content,
        suggestions: intelligentResponse.suggestions
      };
      setMessages(prev => [...prev, aiMessage]);
    }
    setLoading(false);
  };

  // 生成智能回复的增强函数
  const generateIntelligentResponse = (userInput: string, conversationHistory: AIMessage[]) => {
    const input = userInput.toLowerCase().trim();

    // 分析用户意图和上下文
    const context = analyzeContext(userInput, conversationHistory);

    // 根据不同意图生成个性化回复
    if (context.intent === 'question') {
      return generateQuestionResponse(userInput, context);
    } else if (context.intent === 'problem') {
      return generateProblemResponse(userInput, context);
    } else if (context.intent === 'learning') {
      return generateLearningResponse(userInput, context);
    } else if (context.intent === 'coding') {
      return generateCodingResponse(userInput, context);
    } else {
      return generateGeneralResponse(userInput, context);
    }
  };

  // 分析用户意图和上下文
  const analyzeContext = (input: string, history: AIMessage[]) => {
    const questionWords = ['什么', '如何', '怎么', '为什么', '?', '？', '吗', '呢'];
    const problemWords = ['错误', 'bug', '问题', '失败', '不行', '无法', '报错'];
    const learningWords = ['学习', '教我', '教程', '入门', '基础', '了解'];
    const codingWords = ['代码', '编程', 'python', 'java', 'javascript', 'sql', '函数', '类'];

    let intent = 'general';
    let topic = '';
    let hasCodeBlock = false;

    // 检测意图
    if (questionWords.some(word => input.includes(word))) {
      intent = 'question';
    } else if (problemWords.some(word => input.includes(word))) {
      intent = 'problem';
    } else if (learningWords.some(word => input.includes(word))) {
      intent = 'learning';
    } else if (codingWords.some(word => input.includes(word))) {
      intent = 'coding';
    }

    // 检测主题
    if (input.includes('python') || input.includes('Python')) topic = 'python';
    else if (input.includes('sql') || input.includes('数据库') || input.includes('database')) topic = 'database';
    else if (input.includes('前端') || input.includes('react') || input.includes('vue')) topic = 'frontend';
    else if (input.includes('后端') || input.includes('api') || input.includes('服务端')) topic = 'backend';
    else if (input.includes('算法') || input.includes('数据结构')) topic = 'algorithm';

    // 检测代码块
    hasCodeBlock = input.includes('```') || input.includes('def ') || input.includes('function ') || input.includes('class ');

    return { intent, topic, hasCodeBlock, input };
  };

  // 生成问题回答
  const generateQuestionResponse = (input: string, context: any) => {
    const responses = {
      python: [
        "关于Python，这是一个很好的问题！Python以其简洁的语法和强大的库生态系统而闻名。您具体想了解Python的哪个方面呢？比如基础语法、特定库的使用，还是某个具体的编程概念？",
        "Python是一门非常实用的编程语言！它的应用范围从Web开发到数据科学、人工智能等。您遇到的具体问题是什么？我可以为您提供详细的解答和示例代码。"
      ],
      database: [
        "数据库问题很关键！良好的数据库设计对整个系统的性能影响很大。您是想了解数据库设计原理、SQL查询优化，还是某个具体的数据库操作？",
        "关于数据库，我可以帮您从理论到实践全面解答。您是遇到了性能问题，还是在设计数据库结构时需要建议？请描述更具体的情况。"
      ],
      default: [
        "这是一个很有价值的问题！为了给您最准确的答案，我需要了解更多具体信息。您能详细描述一下您遇到的情况吗？",
        "很高兴为您解答！让我先理解一下您的具体需求，然后提供最合适的解决方案。您可以提供更多背景信息吗？"
      ]
    };

    const topicResponses = responses[context.topic] || responses.default;
    const response = topicResponses[Math.floor(Math.random() * topicResponses.length)];

    return {
      content: response,
      suggestions: generateContextualSuggestions(input)
    };
  };

  // 生成问题解决方案
  const generateProblemResponse = (input: string, context: any) => {
    let response = "";

    if (context.topic === 'python') {
      response = `我理解您遇到了Python相关的问题！🔧

**问题诊断思路：**
1. 检查语法错误 - 查看是否有拼写错误、缺少冒号等
2. 检查逻辑错误 - 代码逻辑是否符合预期
3. 检查环境问题 - 依赖包是否正确安装
4. 检查数据类型 - 变量类型是否匹配

为了更好地帮助您解决问题，请告诉我：
• 具体的错误信息是什么？
• 您的代码片段是怎样的？
• 您期望的结果是什么？

这样我就能为您提供精确的解决方案！`;
    } else if (context.topic === 'database') {
      response = `数据库问题确实让人头疼！💾

**常见问题排查：**
• **连接问题** - 检查连接字符串、网络、权限
• **查询问题** - SQL语法、索引使用、查询优化
• **性能问题** - 慢查询、锁等待、资源不足
• **设计问题** - 表结构、关系设计、范式理论

请告诉我：
• 具体的错误现象是什么？
• 您的操作步骤是怎样的？
• 数据库类型和版本？

我会帮您定位问题并提供解决方案！`;
    } else {
      response = `技术问题需要系统性地解决！🎯

**问题解决方法论：**
1. **问题定义** - 清晰描述问题现象和期望结果
2. **信息收集** - 收集错误日志、环境信息、相关代码
3. **原因分析** - 从多个角度分析可能的根本原因
4. **方案制定** - 设计具体的解决方案和实施步骤
5. **验证测试** - 确认问题是否得到彻底解决

请详细描述您遇到的问题，我会引导您一步步找到解决方案！`;
    }

    return {
      content: response,
      suggestions: ['错误诊断', '代码审查', '性能优化', '最佳实践']
    };
  };

  // 生成学习指导
  const generateLearningResponse = (input: string, context: any) => {
    const learningPaths = {
      python: {
        steps: [
          "1. **基础语法** - 变量、数据类型、控制流",
          "2. **函数和模块** - 代码复用和组织",
          "3. **面向对象** - 类、继承、多态",
          "4. **常用库** - 标准库和第三方库",
          "5. **实战项目** - 综合运用所学知识"
        ],
        resources: ["官方文档", "廖雪峰教程", "LeetCode练习", "GitHub项目"]
      },
      database: {
        steps: [
          "1. **数据库基础** - 关系模型、SQL基础",
          "2. **设计理论** - 范式、ER图设计",
          "3. **查询优化** - 索引、执行计划",
          "4. **高级特性** - 事务、存储过程",
          "5. **实践应用** - 真实项目设计"
        ],
        resources: ["MySQL手册", "数据库系统概念", "SQL必知必会", "实际项目案例"]
      }
    };

    const path = learningPaths[context.topic] || {
      steps: [
        "1. **需求分析** - 明确学习目标和动机",
        "2. **基础知识** - 建立扎实的基础理论",
        "3. **实践练习** - 通过项目巩固知识",
        "4. **深入进阶** - 学习高级概念和最佳实践",
        "5. **持续提升** - 跟上技术发展趋势"
      ],
      resources: ["官方文档", "优质教程", "实战项目", "技术社区"]
    };

    return {
      content: `学习之旅很有趣！📚

**推荐学习路径：**
${path.steps.join('\n')}

**优质学习资源：**
• ${path.resources.join(' • ')}

**学习建议：**
• 设定明确的学习目标和时间规划
• 理论学习与实践项目相结合
• 多写代码、多思考、多总结
• 加入技术社区，与他人交流讨论

您现在处于哪个学习阶段？我可以为您提供更具体的指导！`,
      suggestions: ['制定学习计划', '推荐学习资源', '实践项目建议', '学习技巧分享']
    };
  };

  // 生成编程帮助
  const generateCodingResponse = (input: string, context: any) => {
    return {
      content: `编程需要理论与实践相结合！💻

**我可以帮助您：**
• **代码审查** - 检查代码质量、性能、安全性
• **架构设计** - 设计合理的程序结构和模块划分
• **算法优化** - 提升代码效率和性能
• **调试技巧** - 快速定位和修复问题
• **最佳实践** - 遵循行业标准和规范

**请告诉我：**
• 您想解决什么具体的编程问题？
• 可以分享相关的代码片段吗？
• 您期望达到什么效果？

我会提供专业的技术指导和实用的代码示例！`,
      suggestions: ['代码优化', '架构设计', '调试帮助', '性能提升']
    };
  };

  // 生成通用回复
  const generateGeneralResponse = (input: string, context: any) => {
    return {
      content: `您好！我是您的全能技术助手！🤖

**我可以为您提供全方位的技术支持：**

• **编程开发** - Python、JavaScript、SQL等多语言开发
• **数据库设计** - 架构设计、性能优化、故障排查
• **系统架构** - 微服务、分布式、高可用设计
• **学习指导** - 个性化学习路径和资源推荐
• **问题解决** - 技术难题的分析和解决方案

**如何更好地帮助您：**
请告诉我您的具体需求、遇到的问题，或者分享相关的代码和错误信息。我会根据您的情况提供针对性的专业建议！

有什么技术问题需要我协助解决吗？`,
      suggestions: ['编程问题', '数据库设计', '学习路径', '架构咨询', '故障排查']
    };
  };

  // 根据上下文生成相关建议
  const generateContextualSuggestions = (input: string): string[] => {
    const suggestions = [];

    if (input.toLowerCase().includes('python')) {
      suggestions.push('Python语法帮助', '代码调试', '性能优化');
    }
    if (input.toLowerCase().includes('数据库') || input.toLowerCase().includes('sql')) {
      suggestions.push('数据库设计', 'SQL优化', '性能调优');
    }
    if (input.toLowerCase().includes('学习') || input.toLowerCase().includes('教程')) {
      suggestions.push('学习计划', '资源推荐', '实践项目');
    }
    if (input.toLowerCase().includes('问题') || input.toLowerCase().includes('错误')) {
      suggestions.push('问题诊断', '解决方案', '预防措施');
    }

    // 如果没有特定建议，提供通用建议
    if (suggestions.length === 0) {
      suggestions.push('技术咨询', '代码审查', '最佳实践', '架构设计');
    }

    return suggestions.slice(0, 4); // 最多返回4个建议
  };

  const handleSuggestionClick = (suggestion: string) => {
    setInputValue(suggestion);
  };

  return (
    <div style={{ maxWidth: 800, margin: '0 auto', padding: '20px' }}>
      <Card>
        <Title level={2}>
          <RobotOutlined style={{ marginRight: 8, color: '#1890ff' }} />
          智能AI助手
        </Title>

        <div style={{ height: '500px', overflowY: 'auto', border: '1px solid #f0f0f0', borderRadius: 6, padding: 16, marginBottom: 16 }}>
          <List
            dataSource={messages}
            renderItem={(msg, index) => (
              <List.Item style={{ border: 'none', padding: '8px 0' }}>
                <div style={{ display: 'flex', alignItems: 'flex-start', width: '100%' }}>
                  <Avatar
                    size="small"
                    icon={msg.role === 'user' ? <UserOutlined /> : <RobotOutlined />}
                    style={{
                      backgroundColor: msg.role === 'user' ? '#1890ff' : '#722ed1',
                      marginRight: 12,
                      flexShrink: 0
                    }}
                  />
                  <div style={{ flex: 1 }}>
                    <div style={{
                      background: msg.role === 'user' ? '#e6f7ff' : '#f6f6ff',
                      padding: 12,
                      borderRadius: 8,
                      borderLeft: `3px solid ${msg.role === 'user' ? '#1890ff' : '#722ed1'}`
                    }}>
                      <div style={{ whiteSpace: 'pre-line', lineHeight: 1.6 }}>
                        {msg.content}
                      </div>
                    </div>

                    {msg.suggestions && msg.suggestions.length > 0 && (
                      <div style={{ marginTop: 8 }}>
                        <Text type="secondary" style={{ fontSize: 12 }}>建议：</Text>
                        <div style={{ marginTop: 4 }}>
                          <Space wrap>
                            {msg.suggestions.map((suggestion, idx) => (
                              <Tag
                                key={idx}
                                color="blue"
                                style={{ cursor: 'pointer' }}
                                onClick={() => handleSuggestionClick(suggestion)}
                              >
                                {suggestion}
                              </Tag>
                            ))}
                          </Space>
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              </List.Item>
            )}
          />

          {loading && (
            <div style={{ textAlign: 'center', padding: 20 }}>
              <Space>
                <Spin />
                <Text type="secondary">AI助手正在思考...</Text>
              </Space>
            </div>
          )}
        </div>

        <div style={{ display: 'flex', gap: 8 }}>
          <TextArea
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder="请输入您的问题或需求..."
            autoSize={{ minRows: 2, maxRows: 4 }}
            onPressEnter={(e) => {
              if (!e.shiftKey) {
                e.preventDefault();
                sendMessage();
              }
            }}
            disabled={loading}
          />
          <Button
            type="primary"
            icon={<SendOutlined />}
            onClick={sendMessage}
            loading={loading}
            disabled={!inputValue.trim()}
            style={{ alignSelf: 'flex-end' }}
          >
            发送
          </Button>
        </div>

        <div style={{ marginTop: 12, textAlign: 'center' }}>
          <Text type="secondary" style={{ fontSize: 12 }}>
            💡 提示：按 Enter 发送，Shift+Enter 换行
          </Text>
        </div>
      </Card>
    </div>
  );
};

export default SimpleAIChat;