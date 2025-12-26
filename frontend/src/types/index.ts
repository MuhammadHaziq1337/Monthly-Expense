export interface Profile {
  id: string;
  email: string | null;
  full_name: string | null;
  monthly_salary: number;
  currency: string;
  created_at: string;
  updated_at: string;
}

export interface Category {
  id: string;
  user_id: string | null;
  name: string;
  icon: string;
  color: string;
  type: "fixed" | "variable";
  transaction_type: "expense" | "income" | "both";
  is_default: boolean;
  created_at: string;
}

export interface Transaction {
  id: string;
  user_id: string;
  category_id: string;
  amount: number;
  type: "expense" | "income";
  description: string | null;
  transaction_date: string;
  created_at: string;
  updated_at: string;
  category_name: string | null;
  category_icon: string | null;
  category_color: string | null;
}

export interface Budget {
  id: string;
  user_id: string;
  category_id: string;
  amount: number;
  month: string;
  created_at: string;
  updated_at: string;
  category_name: string | null;
  category_icon: string | null;
  category_color: string | null;
}

export interface BudgetVsActual {
  category_id: string;
  category_name: string;
  icon: string;
  color: string;
  budget_amount: number;
  spent_amount: number;
  remaining: number;
  percentage_used: number;
  is_overspent: boolean;
}

export interface MonthlySummary {
  month: string;
  total_income: number;
  total_expenses: number;
  net_savings: number;
  savings_rate: number;
}

export interface CategoryBreakdown {
  category_id: string | null;
  category_name: string;
  icon: string;
  color: string;
  total_amount: number;
  transaction_count: number;
  percentage: number;
}

export interface SpendingTrend {
  month: string;
  income: number;
  expenses: number;
  savings: number;
}

export interface OverspentCategory {
  category_name: string;
  icon: string;
  budget_amount: number;
  spent_amount: number;
  overspent_by: number;
}

export interface DashboardData {
  summary: MonthlySummary;
  overspent_categories: OverspentCategory[];
  top_expenses: CategoryBreakdown[];
  recent_transactions_count: number;
}

export interface PaginatedResponse<T> {
  transactions: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface ApiError {
  detail: string;
}
