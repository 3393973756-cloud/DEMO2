import React from 'react';
import { Card, Typography, Empty } from 'antd';
import styles from './ProjectPage.module.scss';

const { Title } = Typography;

const ProjectPage: React.FC = () => {
  return (
    <div className={styles.projectPage}>
      <Card>
        <Title level={2}>📁 项目管理</Title>
        <Empty
          description="项目管理功能开发中..."
          image={Empty.PRESENTED_IMAGE_SIMPLE}
        />
      </Card>
    </div>
  );
};

export default ProjectPage;