import React from 'react';
import SimpleAIChat from '../components/SimpleAIChat';
import { Typography } from 'antd';

const { Title } = Typography;

const ChatPage: React.FC = () => {
  return (
    <div style={{ padding: '20px' }}>
      <Title level={2}>
        💬 智能AI助手
      </Title>
      <SimpleAIChat />
    </div>
  );
};

export default ChatPage;