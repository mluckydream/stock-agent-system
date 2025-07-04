import { create } from 'zustand';

interface Alert {
  id: string;
  title: string;
  message: string;
  priority: 'low' | 'medium' | 'high' | 'urgent';
  timestamp: string;
  symbol?: string;
}

interface MarketData {
  market_stats?: {
    total_stocks: number;
    rising_stocks: number;
    falling_stocks: number;
    rising_ratio: number;
    falling_ratio: number;
  };
  top_gainers?: any[];
  top_losers?: any[];
  top_volume?: any[];
}

interface RealtimeData {
  [symbol: string]: {
    current_price?: number;
    change?: number;
    volume?: number;
    amount?: number;
    high?: number;
    low?: number;
    dates?: string[];
    kline?: number[][];
    ma5?: number[];
    ma10?: number[];
    ma20?: number[];
  };
}

interface AnalysisResult {
  workflow_id: string;
  status: string;
  results?: {
    data?: any;
    technical_analysis?: any;
    llm_analysis?: any;
    visualization?: any;
  };
  timestamp?: string;
}

interface NewsItem {
  title: string;
  summary: string;
  source: string;
  publish_time: string;
  link?: string;
  category?: string;
  sentiment?: string;
  // Mining mode properties
  keywordMatches?: string[];
  impactScore?: number;
  freshness?: number;
  analysisDate?: string;
}

interface StockStore {
  // 状态
  marketData: MarketData | null;
  realtimeData: RealtimeData;
  alerts: Alert[];
  analysisResults: AnalysisResult[];
  news: NewsItem[];
  selectedSymbol: string;
  loading: boolean;
  
  // Actions
  setMarketData: (data: MarketData) => void;
  setRealtimeData: (symbol: string, data: any) => void;
  addAlert: (alert: Alert) => void;
  removeAlert: (id: string) => void;
  addAnalysisResult: (result: AnalysisResult) => void;
  setNews: (news: NewsItem[]) => void;
  setSelectedSymbol: (symbol: string) => void;
  setLoading: (loading: boolean) => void;
  
  // WebSocket连接状态
  wsConnected: boolean;
  setWsConnected: (connected: boolean) => void;
}

export const useStockStore = create<StockStore>((set, get) => ({
  // 初始状态
  marketData: null,
  realtimeData: {},
  alerts: [],
  analysisResults: [],
  news: [],
  selectedSymbol: '000001',
  loading: false,
  wsConnected: false,

  // Actions
  setMarketData: (data: MarketData) => {
    set({ marketData: data });
  },

  setRealtimeData: (symbol: string, data: any) => {
    set((state) => ({
      realtimeData: {
        ...state.realtimeData,
        [symbol]: {
          ...state.realtimeData[symbol],
          ...data
        }
      }
    }));
  },

  addAlert: (alert: Alert) => {
    set((state) => ({
      alerts: [alert, ...state.alerts].slice(0, 100) // 保留最新100条
    }));
  },

  removeAlert: (id: string) => {
    set((state) => ({
      alerts: state.alerts.filter(alert => alert.id !== id)
    }));
  },

  addAnalysisResult: (result: AnalysisResult) => {
    set((state) => ({
      analysisResults: [result, ...state.analysisResults].slice(0, 50) // 保留最新50条
    }));
  },

  setNews: (news: NewsItem[]) => {
    set({ news });
  },

  setSelectedSymbol: (symbol: string) => {
    set({ selectedSymbol: symbol });
  },

  setLoading: (loading: boolean) => {
    set({ loading });
  },

  setWsConnected: (connected: boolean) => {
    set({ wsConnected: connected });
  }
}));