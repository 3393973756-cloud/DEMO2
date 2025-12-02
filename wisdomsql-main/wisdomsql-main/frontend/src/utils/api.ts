// API配置和工具函数

// API基础配置
export const API_CONFIG = {
  BASE_URL: 'http://localhost:8001',
  API_VERSION: 'v1',
  TIMEOUT: 30000, // 30秒超时
};

// 构建完整的API URL
export const buildApiUrl = (path: string): string => {
  const baseUrl = API_CONFIG.BASE_URL;
  const version = API_CONFIG.API_VERSION;

  // 确保path以/开头
  const cleanPath = path.startsWith('/') ? path : `/${path}`;

  // 构建完整URL
  return `${baseUrl}/api/${version}${cleanPath}`;
};

// 通用API请求函数
export const apiRequest = async (
  method: 'GET' | 'POST' | 'PUT' | 'DELETE',
  url: string,
  data?: any,
  params?: Record<string, any>
): Promise<Response> => {
  const fullUrl = buildApiUrl(url);

  // 构建URL参数
  let finalUrl = fullUrl;
  if (params) {
    const searchParams = new URLSearchParams();
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== null) {
        searchParams.append(key, String(value));
      }
    });
    const paramString = searchParams.toString();
    if (paramString) {
      finalUrl += `${finalUrl.includes('?') ? '&' : '?'}${paramString}`;
    }
  }

  // 构建请求选项
  const options: RequestInit = {
    method,
    headers: {
      'Content-Type': 'application/json',
      'Accept': 'application/json',
    },
  };

  if (data && (method === 'POST' || method === 'PUT')) {
    options.body = JSON.stringify(data);
  }

  // 添加超时控制
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), API_CONFIG.TIMEOUT);
  options.signal = controller.signal;

  try {
    console.log(`API Request: ${method} ${finalUrl}`, data || params || '');

    const response = await fetch(finalUrl, options);
    clearTimeout(timeoutId);

    console.log(`API Response: ${response.status} ${response.statusText}`);

    return response;
  } catch (error) {
    clearTimeout(timeoutId);
    console.error('API Request Error:', error);
    throw error;
  }
};

// 便捷方法
export const api = {
  get: (url: string, params?: Record<string, any>) =>
    apiRequest('GET', url, undefined, params),

  post: (url: string, data?: any, params?: Record<string, any>) =>
    apiRequest('POST', url, data, params),

  put: (url: string, data?: any) =>
    apiRequest('PUT', url, data),

  delete: (url: string) =>
    apiRequest('DELETE', url),
};

// 错误处理工具
export const handleApiError = (error: any): string => {
  if (error.name === 'AbortError') {
    return '请求超时，请检查网络连接后重试';
  }

  if (error.response) {
    const status = error.response.status;
    switch (status) {
      case 400:
        return '请求参数错误';
      case 401:
        return '未授权访问';
      case 403:
        return '访问被拒绝';
      case 404:
        return '请求的资源不存在';
      case 500:
        return '服务器内部错误';
      case 502:
        return '网关错误';
      case 503:
        return '服务暂不可用';
      default:
        return `网络错误: ${status}`;
    }
  }

  if (error.message) {
    if (error.message.includes('fetch')) {
      return '网络连接失败，请检查后端服务是否启动';
    }
    return error.message;
  }

  return '发生未知错误，请稍后重试';
};

// 具体的API端点
export const API_ENDPOINTS = {
  // 聊天相关
  CHAT: {
    START: '/chat/start',
    MESSAGE: '/chat/{sessionId}/message',
    HISTORY: '/chat/{sessionId}/history',
    SESSIONS: '/chat/sessions',
    END: '/chat/{sessionId}',
  },

  // 项目相关
  PROJECT: {
    CREATE: '/projects',
    GET: '/projects/{projectId}',
    UPDATE: '/projects/{projectId}',
    DELETE: '/projects/{projectId}',
    LIST: '/projects',
  },

  // 需求分析
  ANALYSIS: {
    ANALYZE: '/analysis/analyze',
    GENERATE_ER: '/analysis/generate-er',
    GENERATE_SCHEMA: '/analysis/generate-schema',
  },

  // SQL生成
  SQL: {
    GENERATE: '/sql/generate',
    OPTIMIZE: '/sql/optimize',
    VALIDATE: '/sql/validate',
  },

  // Python代码生成
  PYTHON: {
    GENERATE: '/python/generate',
    DOWNLOAD: '/python/download',
  },

  // AI助手
  AI_ASSISTANT: {
    CHAT: '/chat/quick-chat',
  },
};

// 参数替换工具
export const replaceUrlParams = (template: string, params: Record<string, string>): string => {
  let result = template;
  Object.entries(params).forEach(([key, value]) => {
    result = result.replace(`{${key}}`, value);
  });
  return result;
};