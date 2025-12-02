import React from 'react'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { Layout } from 'antd'
import Sidebar from './components/Layout/Sidebar'
import Header from './components/Layout/Header'
import HomePage from './pages/HomePage'
import ProjectPage from './pages/ProjectPage'
import AnalysisPage from './pages/AnalysisPage'
import ERModelPage from './pages/ERModelPage'
import SQLPage from './pages/SQLPage'
import PythonPage from './pages/PythonPage'
import QuickPython from './pages/QuickPython'
import ChatPage from './pages/ChatPage'
import ApiTestPage from './test/ApiTestPage'
import styles from './App.module.scss'

const { Content } = Layout

function App() {
  return (
    <Router>
      <Layout className={styles.appLayout}>
        <Sidebar />
        <Layout>
          <Header />
          <Content className={styles.content}>
            <Routes>
              <Route path="/" element={<HomePage />} />
              <Route path="/project/:id" element={<ProjectPage />} />
              <Route path="/projects" element={<ProjectPage />} />
              <Route path="/analysis" element={<AnalysisPage />} />
              <Route path="/er-model" element={<ERModelPage />} />
              <Route path="/sql" element={<SQLPage />} />
              <Route path="/python" element={<PythonPage />} />
              <Route path="/quick-python" element={<QuickPython />} />
              <Route path="/chat" element={<ChatPage />} />
              <Route path="/api-test" element={<ApiTestPage />} />
            </Routes>
          </Content>
        </Layout>
      </Layout>
    </Router>
  )
}

export default App