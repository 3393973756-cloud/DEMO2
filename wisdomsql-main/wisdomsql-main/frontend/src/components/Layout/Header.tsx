import React from 'react';
import { Layout, Button, Space } from 'antd';
import { GithubOutlined, QuestionCircleOutlined } from '@ant-design/icons';
import styles from './Header.module.scss';

const { Header: AntHeader } = Layout;

const Header: React.FC = () => {
  const handleHelp = () => {
    // 打开帮助文档
    window.open('/docs', '_blank');
  };

  const handleGitHub = () => {
    // 打开 GitHub 仓库
    window.open('https://github.com/your-repo/wisdomsql', '_blank');
  };

  return (
    <AntHeader className={styles.header}>
      <div className={styles.left}>
        <h1 className={styles.title}>
          🧠 WisdomSQL - 智能数据库设计助手
        </h1>
      </div>

      <div className={styles.right}>
        <Space size="middle">
          <Button
            type="text"
            icon={<QuestionCircleOutlined />}
            onClick={handleHelp}
            className={styles.helpButton}
          >
            帮助文档
          </Button>
          <Button
            type="text"
            icon={<GithubOutlined />}
            onClick={handleGitHub}
            className={styles.githubButton}
          >
            GitHub
          </Button>
        </Space>
      </div>
    </AntHeader>
  );
};

export default Header;