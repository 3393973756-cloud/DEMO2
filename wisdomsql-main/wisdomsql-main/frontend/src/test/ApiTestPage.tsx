import React, { useState } from 'react';
import { Card, Button, message, Typography, Space, Alert, Spin } from 'antd';
import { api, API_ENDPOINTS, handleApiError, replaceUrlParams } from '../utils/api';

const { Title, Paragraph } = Typography;

const ApiTestPage: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState<string[]>([]);

  const addResult = (test: string, result: string, isSuccess: boolean) => {
    const status = isSuccess ? '✅' : '❌';
    setResults(prev => [...prev, `${status} ${test}: ${result}`]);
  };

  const testChatAPI = async () => {
    setLoading(true);
    setResults([]);

    try {
      // Test 1: Start chat session
      addResult('开始聊天会话', '测试中...', true);
      const sessionResponse = await api.post(API_ENDPOINTS.CHAT.START, undefined, { project_id: 'test_project' });

      if (sessionResponse.ok) {
        const sessionData = await sessionResponse.json();
        addResult('开始聊天会话', `成功 - 会话ID: ${sessionData.session_id.substring(0, 8)}...`, true);

        // Test 2: Send message
        addResult('发送消息', '测试中...', true);
        const messageUrl = replaceUrlParams(API_ENDPOINTS.CHAT.MESSAGE, { sessionId: sessionData.session_id });
        const messageResponse = await api.post(messageUrl, undefined, { message: '测试消息：我想设计一个数据库' });

        if (messageResponse.ok) {
          const messageData = await messageResponse.json();
          addResult('发送消息', `成功 - 回复长度: ${messageData.message.length} 字符`, true);
          addResult('消息建议', `建议数量: ${messageData.suggestions?.length || 0}`, true);
        } else {
          addResult('发送消息', `失败 - ${messageResponse.status}`, false);
        }

        // Test 3: Get history
        addResult('获取聊天历史', '测试中...', true);
        const historyUrl = replaceUrlParams(API_ENDPOINTS.CHAT.HISTORY, { sessionId: sessionData.session_id });
        const historyResponse = await api.get(historyUrl);

        if (historyResponse.ok) {
          const historyData = await historyResponse.json();
          addResult('获取聊天历史', `成功 - 消息数: ${historyData.messages.length}`, true);
        } else {
          addResult('获取聊天历史', `失败 - ${historyResponse.status}`, false);
        }

        // Test 4: End session
        addResult('结束会话', '测试中...', true);
        const endUrl = replaceUrlParams(API_ENDPOINTS.CHAT.END, { sessionId: sessionData.session_id });
        const endResponse = await api.delete(endUrl);

        if (endResponse.ok) {
          addResult('结束会话', '成功', true);
        } else {
          addResult('结束会话', `失败 - ${endResponse.status}`, false);
        }

      } else {
        addResult('开始聊天会话', `失败 - ${sessionResponse.status}`, false);
      }

    } catch (error) {
      addResult('测试异常', handleApiError(error), false);
    } finally {
      setLoading(false);
    }
  };

  const testDirectConnection = async () => {
    setLoading(true);
    setResults([]);

    try {
      // Direct fetch test for comparison
      addResult('直接连接测试', '测试中...', true);

      const response = await fetch('http://localhost:8001/api/v1/chat/sessions', {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        }
      });

      if (response.ok) {
        const data = await response.json();
        addResult('直接连接测试', `成功 - 会话数: ${data.sessions?.length || 0}`, true);
      } else {
        addResult('直接连接测试', `失败 - ${response.status}`, false);
      }

    } catch (error) {
      addResult('直接连接测试', handleApiError(error), false);
    } finally {
      setLoading(false);
    }
  };

  const clearResults = () => {
    setResults([]);
  };

  return (
    <div style={{ padding: '24px', maxWidth: '800px', margin: '0 auto' }}>
      <Card>
        <Title level={2}>API 连接测试</Title>
        <Paragraph>
          测试前端与后端API的连接状态，检查网络配置是否正确。
        </Paragraph>

        <Space style={{ marginBottom: '16px' }}>
          <Button
            type="primary"
            onClick={testChatAPI}
            loading={loading}
          >
            测试聊天API (使用新配置)
          </Button>

          <Button
            onClick={testDirectConnection}
            loading={loading}
          >
            测试直接连接
          </Button>

          <Button onClick={clearResults}>
            清空结果
          </Button>
        </Space>

        {results.length > 0 && (
          <Card title="测试结果" size="small">
            {results.map((result, index) => (
              <div key={index} style={{
                marginBottom: '8px',
                padding: '8px',
                backgroundColor: result.includes('✅') ? '#f6ffed' : '#fff2f0',
                border: `1px solid ${result.includes('✅') ? '#b7eb8f' : '#ffccc7'}`,
                borderRadius: '4px'
              }}>
                {result}
              </div>
            ))}
          </Card>
        )}

        {loading && (
          <div style={{ textAlign: 'center', padding: '20px' }}>
            <Spin size="large" />
            <div style={{ marginTop: '16px' }}>正在测试API连接...</div>
          </div>
        )}

        <Alert
          message="测试说明"
          description={
            <div>
              <p>• <strong>新配置测试</strong>: 使用统一的API工具函数进行测试</p>
              <p>• <strong>直接连接测试</strong>: 使用原始fetch方式进行对比测试</p>
              <p>• 如果新配置测试成功，说明API配置修复有效</p>
              <p>• 如果直接连接成功但新配置失败，需要检查API工具函数</p>
            </div>
          }
          type="info"
          showIcon
          style={{ marginTop: '16px' }}
        />
      </Card>
    </div>
  );
};

export default ApiTestPage;