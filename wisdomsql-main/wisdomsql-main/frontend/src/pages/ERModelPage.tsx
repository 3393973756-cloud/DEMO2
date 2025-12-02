import React from 'react';
import { Typography, Divider } from 'antd';
import styles from './ERModelPage.module.scss';
import SQLEditor from '../components/Editor/SQLEditor';

const { Title, Paragraph } = Typography;

const ERModelPage: React.FC = () => {
  return (
    <div className={styles.erModelPage}>
      <div className={styles.pageHeader}>
        <Title level={2}>📊 E-R 模型设计</Title>
        <Paragraph type="secondary" style={{ fontSize: 16, marginTop: 8 }}>
          输入 SQL 建表语句，自动生成实体关系图，支持多种布局算法和导出功能
        </Paragraph>
      </div>

      <Divider />

      <div className={styles.pageContent}>
        <SQLEditor />
      </div>
    </div>
  );
};

export default ERModelPage;