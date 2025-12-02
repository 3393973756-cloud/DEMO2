import React from 'react';
import { Layout, Menu } from 'antd';
import { useNavigate, useLocation } from 'react-router-dom';
import {
  DatabaseOutlined,
  ProjectOutlined,
  NodeIndexOutlined,
  CodeOutlined,
  MessageOutlined,
  HomeOutlined
} from '@ant-design/icons';
import styles from './Sidebar.module.scss';

const { Sider } = Layout;

const Sidebar: React.FC = () => {
  const navigate = useNavigate();
  const location = useLocation();

  const menuItems = [
    {
      key: '/',
      icon: <HomeOutlined />,
      label: '首页',
    },
    {
      key: '/projects',
      icon: <ProjectOutlined />,
      label: '项目管理',
    },
    {
      key: '/analysis',
      icon: <NodeIndexOutlined />,
      label: '需求分析',
    },
    {
      key: '/er-model',
      icon: <DatabaseOutlined />,
      label: 'E-R 建模',
    },
    {
      key: '/sql',
      icon: <CodeOutlined />,
      label: 'SQL 生成',
    },
    {
      key: '/quick-python',
      icon: <CodeOutlined />,
      label: 'Python 生成',
    },
    {
      key: '/chat',
      icon: <MessageOutlined />,
      label: 'AI 助手',
    },
  ];

  const handleMenuClick = ({ key }: { key: string }) => {
    navigate(key);
  };

  const getSelectedKey = () => {
    const path = location.pathname;
    if (path === '/') return ['/'];
    if (path.startsWith('/project')) return ['/projects'];
    if (path.startsWith('/analysis')) return ['/analysis'];
    if (path.startsWith('/er-model')) return ['/er-model'];
    if (path.startsWith('/sql')) return ['/sql'];
    if (path.startsWith('/python') || path.startsWith('/quick-python')) return ['/quick-python'];
    if (path.startsWith('/chat')) return ['/chat'];
    return [path];
  };

  return (
    <Sider width={250} className={styles.sidebar}>
      <div className={styles.logo}>
        <DatabaseOutlined className={styles.logoIcon} />
        <span className={styles.logoText}>WisdomSQL</span>
      </div>

      <Menu
        mode="inline"
        selectedKeys={getSelectedKey()}
        items={menuItems}
        onClick={handleMenuClick}
        className={styles.menu}
      />

      <div className={styles.footer}>
        <div className={styles.version}>
          v1.0.0
        </div>
        <div className={styles.description}>
          🧠 智能数据库设计助手
        </div>
      </div>
    </Sider>
  );
};

export default Sidebar;