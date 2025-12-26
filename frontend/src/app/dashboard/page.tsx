"use client";

import { useEffect, useState } from "react";
import { Header } from "@/components/layout/Header";
import { StatCard } from "@/components/ui/StatCard";
import { ProgressBar } from "@/components/ui/ProgressBar";
import { StatCardSkeleton, ChartSkeleton } from "@/components/ui/Skeleton";
import { EmptyState } from "@/components/ui/EmptyState";
import { Modal } from "@/components/ui/Modal";
import { SpendingChart } from "@/components/charts/SpendingChart";
import { CategoryPieChart } from "@/components/charts/CategoryPieChart";
import { TransactionForm } from "@/components/forms/TransactionForm";
import { api } from "@/lib/api";
import { formatCurrency, formatMonth } from "@/lib/utils";
import {
  DashboardData,
  SpendingTrend,
  CategoryBreakdown,
  MonthlySummary,
} from "@/types";
import {
  TrendingUp,
  TrendingDown,
  Wallet,
  PiggyBank,
  AlertTriangle,
  Plus,
  Receipt,
} from "lucide-react";

export default function DashboardPage() {
  const [loading, setLoading] = useState(true);
  const [dashboard, setDashboard] = useState<DashboardData | null>(null);
  const [trends, setTrends] = useState<SpendingTrend[]>([]);
  const [breakdown, setBreakdown] = useState<CategoryBreakdown[]>([]);
  const [showAddTransaction, setShowAddTransaction] = useState(false);

  const fetchData = async () => {
    try {
      const [dashboardData, trendsData, breakdownData] = await Promise.all([
        api.get<DashboardData>("/analytics/dashboard"),
        api.get<{ trends: SpendingTrend[] }>("/analytics/trends", { months: "6" }),
        api.get<{ items: CategoryBreakdown[] }>("/analytics/breakdown"),
      ]);
      setDashboard(dashboardData);
      setTrends(trendsData.trends);
      setBreakdown(breakdownData.items);
    } catch (error) {
      console.error("Failed to fetch dashboard data:", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleTransactionSuccess = () => {
    setShowAddTransaction(false);
    fetchData();
  };

  if (loading) {
    return (
      <>
        <Header title="Dashboard" subtitle="Your financial overview" />
        <div className="p-8 space-y-8">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {[...Array(4)].map((_, i) => (
              <StatCardSkeleton key={i} />
            ))}
          </div>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <ChartSkeleton />
            <ChartSkeleton />
          </div>
        </div>
      </>
    );
  }

  const summary = dashboard?.summary || {
    total_income: 0,
    total_expenses: 0,
    net_savings: 0,
    savings_rate: 0,
    month: new Date().toISOString(),
  };

  return (
    <>
      <Header
        title="Dashboard"
        subtitle={`Overview for ${formatMonth(summary.month)}`}
      />

      <div className="p-8 space-y-8">
        {/* Quick Add Button */}
        <button
          onClick={() => setShowAddTransaction(true)}
          className="fixed bottom-8 right-8 w-14 h-14 rounded-full bg-primary hover:bg-primary/90 text-white shadow-lg shadow-primary/25 flex items-center justify-center transition-all hover:scale-105 z-40"
        >
          <Plus className="w-6 h-6" />
        </button>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <StatCard
            title="Total Income"
            value={formatCurrency(Number(summary.total_income))}
            icon={TrendingUp}
            iconColor="text-success"
            className="animate-in opacity-0 stagger-1"
          />
          <StatCard
            title="Total Expenses"
            value={formatCurrency(Number(summary.total_expenses))}
            icon={TrendingDown}
            iconColor="text-destructive"
            className="animate-in opacity-0 stagger-2"
          />
          <StatCard
            title="Net Savings"
            value={formatCurrency(Number(summary.net_savings))}
            icon={PiggyBank}
            iconColor="text-primary"
            className="animate-in opacity-0 stagger-3"
          />
          <StatCard
            title="Savings Rate"
            value={`${Number(summary.savings_rate).toFixed(1)}%`}
            icon={Wallet}
            iconColor="text-accent"
            className="animate-in opacity-0 stagger-4"
          />
        </div>

        {/* Overspent Alert */}
        {dashboard?.overspent_categories &&
          dashboard.overspent_categories.length > 0 && (
            <div className="glass rounded-xl p-6 border-warning/20 animate-in opacity-0 stagger-5">
              <div className="flex items-center gap-3 mb-4">
                <div className="w-10 h-10 rounded-lg bg-warning/10 flex items-center justify-center">
                  <AlertTriangle className="w-5 h-5 text-warning" />
                </div>
                <div>
                  <h3 className="font-display font-semibold">Budget Alerts</h3>
                  <p className="text-sm text-muted-foreground">
                    {dashboard.overspent_categories.length} categories over budget
                  </p>
                </div>
              </div>
              <div className="space-y-3">
                {dashboard.overspent_categories.slice(0, 3).map((cat) => (
                  <div
                    key={cat.category_name}
                    className="flex items-center justify-between p-3 rounded-lg bg-warning/5"
                  >
                    <span className="font-medium">{cat.category_name}</span>
                    <span className="text-destructive font-medium">
                      +{formatCurrency(Number(cat.overspent_by))}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}

        {/* Charts Row */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Spending Trends */}
          <div className="stat-card animate-in opacity-0" style={{ animationDelay: "0.6s" }}>
            <h3 className="font-display text-lg font-semibold mb-6">
              Spending Trends
            </h3>
            {trends.length > 0 ? (
              <SpendingChart data={trends} />
            ) : (
              <EmptyState
                icon={Receipt}
                title="No data yet"
                description="Start adding transactions to see your spending trends"
              />
            )}
          </div>

          {/* Category Breakdown */}
          <div className="stat-card animate-in opacity-0" style={{ animationDelay: "0.7s" }}>
            <h3 className="font-display text-lg font-semibold mb-6">
              Expense Breakdown
            </h3>
            {breakdown.length > 0 ? (
              <CategoryPieChart data={breakdown} />
            ) : (
              <EmptyState
                icon={Receipt}
                title="No expenses yet"
                description="Your expense breakdown will appear here"
              />
            )}
          </div>
        </div>

        {/* Top Expenses */}
        {dashboard?.top_expenses && dashboard.top_expenses.length > 0 && (
          <div className="stat-card animate-in opacity-0" style={{ animationDelay: "0.8s" }}>
            <h3 className="font-display text-lg font-semibold mb-6">
              Top Spending Categories
            </h3>
            <div className="space-y-4">
              {dashboard.top_expenses.slice(0, 5).map((expense) => (
                <div key={expense.category_name} className="space-y-2">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div
                        className="w-3 h-3 rounded-full"
                        style={{ backgroundColor: expense.color }}
                      />
                      <span className="font-medium">{expense.category_name}</span>
                    </div>
                    <div className="text-right">
                      <p className="font-semibold">
                        {formatCurrency(Number(expense.total_amount))}
                      </p>
                      <p className="text-xs text-muted-foreground">
                        {Number(expense.percentage).toFixed(1)}%
                      </p>
                    </div>
                  </div>
                  <ProgressBar
                    value={Number(expense.percentage)}
                    max={100}
                    size="sm"
                    barClassName={`bg-[${expense.color}]`}
                  />
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Add Transaction Modal */}
      <Modal
        isOpen={showAddTransaction}
        onClose={() => setShowAddTransaction(false)}
        title="Add Transaction"
      >
        <TransactionForm
          onSuccess={handleTransactionSuccess}
          onCancel={() => setShowAddTransaction(false)}
        />
      </Modal>
    </>
  );
}
