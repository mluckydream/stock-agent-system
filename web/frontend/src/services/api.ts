import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8001';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// 请求拦截器
apiClient.interceptors.request.use(
  (config) => {
    console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// 响应拦截器
apiClient.interceptors.response.use(
  (response) => {
    return response.data;
  },
  (error) => {
    console.error('API Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

export interface ApiResponse<T = any> {
  success: boolean;
  data?: T;
  error?: string;
  timestamp: string;
}

export interface AnalysisRequest {
  symbol: string;
  analysis_type?: string;
  start_date?: string;
  end_date?: string;
  parameters?: Record<string, any>;
}

export interface AlertRuleRequest {
  symbol: string;
  alert_type: string;
  condition: Record<string, any>;
  priority?: number;
  enabled?: boolean;
}

export const api = {
  // 系统健康检查
  healthCheck: (): Promise<ApiResponse> => {
    return apiClient.get('/health');
  },

  // 分析相关API
  startAnalysis: (request: AnalysisRequest): Promise<ApiResponse> => {
    return apiClient.post('/analysis/start', request);
  },

  getAnalysisStatus: (workflowId: string): Promise<ApiResponse> => {
    return apiClient.get(`/analysis/status/${workflowId}`);
  },

  listWorkflows: (): Promise<ApiResponse> => {
    return apiClient.get('/analysis/workflows');
  },

  // 数据相关API
  getRealtimeData: (symbol: string): Promise<ApiResponse> => {
    return apiClient.post(`/data/realtime/${symbol}`);
  },

  getMarketOverview: (): Promise<ApiResponse> => {
    return apiClient.get('/market/overview');
  },

  // 新闻相关API
  getLatestNews: (keywords?: string[]): Promise<ApiResponse> => {
    return apiClient.post('/news/latest', { keywords });
  },

  // 提醒相关API
  addAlertRule: (request: AlertRuleRequest): Promise<ApiResponse> => {
    return apiClient.post('/alerts/rules', request);
  },

  getAlertHistory: (symbol?: string, limit?: number): Promise<ApiResponse> => {
    const params = new URLSearchParams();
    if (symbol) params.append('symbol', symbol);
    if (limit) params.append('limit', limit.toString());
    
    return apiClient.get(`/alerts/history?${params.toString()}`);
  },

  // 可视化相关API
  getVisualizationRecommendations: (
    analysisReport: Record<string, any>,
    dataTypes: string[]
  ): Promise<ApiResponse> => {
    return apiClient.post('/visualization/recommend', {
      analysis_report: analysisReport,
      data_types: dataTypes
    });
  },
};

export default api;