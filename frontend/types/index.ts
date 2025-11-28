/** TypeScript type definitions. */

export interface Transaction {
  id: string;
  store_id: string;
  date: string;
  item_name: string;
  category: string;
  quantity: string;
  unit_price: string;
  cost_price: string;
  revenue: string;
  cost: string;
  profit: string;
  profit_margin: string | null;
  transaction_type: 'sale' | 'return' | 'refund' | 'writeoff';
  supplier?: string;
  currency: string;
}

export interface AnalyticsSummary {
  total_revenue: string;
  total_cost: string;
  total_profit: string;
  total_transactions: number;
  total_items_sold: string;
  profit_margin: string | null;
  period_start: string | null;
  period_end: string | null;
}

export interface TopItem {
  item_name: string;
  category: string;
  total_revenue: string;
  total_quantity: string;
  total_profit: string;
  profit_margin: string | null;
  avg_unit_price: string;
}

export interface CategoryBreakdown {
  category: string;
  total_revenue: string;
  total_cost: string;
  total_profit: string;
  profit_margin: string | null;
  total_transactions: number;
}

export interface ProfitLossData {
  period: string;
  revenue: string;
  cost: string;
  profit: string;
  profit_margin: string | null;
}

export interface Insight {
  type: 'info' | 'warning' | 'success' | 'error';
  title: string;
  message: string;
  priority: 'low' | 'medium' | 'high';
}

export interface UploadBatch {
  id: string;
  store_id: string;
  filename: string;
  file_type: string;
  status: 'processing' | 'completed' | 'failed';
  rows_processed: number;
  rows_successful: number;
  rows_failed: number;
  duplicates_found: number;
  errors: Array<{ row?: number; error: string; field?: string }>;
  created_at: string;
  completed_at?: string;
}

export interface PaginatedResponse<T> {
  transactions: T[];
  pagination: {
    page: number;
    page_size: number;
    total: number;
    total_pages: number;
    has_next: boolean;
    has_prev: boolean;
  };
}
