"use client";

import { useEffect, useState } from "react";
import { Header } from "@/components/layout/Header";
import { StatCard } from "@/components/ui/StatCard";
import { StatCardSkeleton, ChartSkeleton } from "@/components/ui/Skeleton";
import { SpendingChart } from "@/components/charts/SpendingChart";
import { CategoryPieChart } from "@/components/charts/CategoryPieChart";
import { api } from "@/lib/api";
import { formatCurrency, formatMonth, getMonthStart, cn } from "@/lib/utils";
import {
  MonthlySummary,
  SpendingTrend,
  CategoryBreakdown,
} from "@/types";
import {
  TrendingUp,
  TrendingDown,
  PiggyBank,
  Percent,
  ChevronLeft,
  ChevronRight,
  BarChart3,
} from "lucide-react";

export default function AnalyticsPage() {
  const [loading, setLoading] = useState(true);
  const [currentMonth, setCurrentMonth] = useState(new Date());
  const [summary, setSummary] = useState<{
    current_month: MonthlySummary;
    income_change_percent: number | null;
    expense_change_percent: number | null;
  } | null>(null);
  const [trends, setTrends] = useState<SpendingTrend[]>([]);
  const [expenseBreakdown, setExpenseBreakdown] = useState<CategoryBreakdown[]>([]);
  const [incomeBreakdown, setIncomeBreakdown] = useState<CategoryBreakdown[]>([]);
  const [monthsRange, setMonthsRange] = useState(6);

  const fetchData = async () => {
    setLoading(true);
    try {
      const monthStr = getMonthStart(currentMonth);
      const [summaryRes, trendsRes, expenseRes, incomeRes] = await Promise.all([
        api.get<{
          current_month: MonthlySummary;
          income_change_percent: number | null;
          expense_change_percent: number | null;
        }>("/analytics/summary", { month: monthStr }),
        api.get<{ trends: SpendingTrend[] }>("/analytics/trends", {
          months: monthsRange.toString(),
        }),
        api.get<{ items: CategoryBreakdown[] }>("/analytics/breakdown", {
          month: monthStr,
          type: "expense",
        }),
        api.get<{ items: CategoryBreakdown[] }>("/analytics/breakdown", {
          month: monthStr,
          type: "income",
        }),
      ]);
      setSummary(summaryRes);
      setTrends(trendsRes.trends);
      setExpenseBreakdown(expenseRes.items);
      setIncomeBreakdown(incomeRes.items);
    } catch (error) {
      console.error("Failed to fetch analytics:", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [currentMonth, monthsRange]);

  const handlePrevMonth = () => {
    setCurrentMonth(new Date(currentMonth.setMonth(currentMonth.getMonth() - 1)));
  };

  const handleNextMonth = () => {
    setCurrentMonth(new Date(currentMonth.setMonth(currentMonth.getMonth() + 1)));
  };

  return (
    <>
      <Header title="Analytics" subtitle="Deep dive into your financial data" />

      <div className="p-8 space-y-8">
        {/* Month Navigation */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <button
              onClick={handlePrevMonth}
              className="p-2 rounded-lg hover:bg-white/5 transition-colors"
            >
              <ChevronLeft className="w-5 h-5" />
            </button>
            <h2 className="text-xl font-display font-semibold min-w-[180px] text-center">
              {formatMonth(currentMonth.toISOString())}
            </h2>
            <button
              onClick={handleNextMonth}
              className="p-2 rounded-lg hover:bg-white/5 transition-colors"
            >
              <ChevronRight className="w-5 h-5" />
            </button>
          </div>

          {/* Range Selector */}
          <div className="flex gap-2">
            {[3, 6, 12].map((months) => (
              <button
                key={months}
                onClick={() => setMonthsRange(months)}
                className={cn(
                  "px-4 py-2 rounded-lg font-medium transition-colors",
                  monthsRange === months
                    ? "bg-primary text-white"
                    : "bg-secondary text-muted-foreground hover:text-foreground"
                )}
              >
                {months}M
              </button>
            ))}
          </div>
        </div>

        {/* Stats Grid */}
        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {[...Array(4)].map((_, i) => (
              <StatCardSkeleton key={i} />
            ))}
          </div>
        ) : summary ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            <StatCard
              title="Total Income"
              value={formatCurrency(Number(summary.current_month.total_income))}
              change={
                summary.income_change_percent
                  ? Number(summary.income_change_percent)
                  : undefined
              }
              changeLabel="vs last month"
              icon={TrendingUp}
              iconColor="text-success"
            />
            <StatCard
              title="Total Expenses"
              value={formatCurrency(Number(summary.current_month.total_expenses))}
              change={
                summary.expense_change_percent
                  ? Number(summary.expense_change_percent)
                  : undefined
              }
              changeLabel="vs last month"
              icon={TrendingDown}
              iconColor="text-destructive"
            />
            <StatCard
              title="Net Savings"
              value={formatCurrency(Number(summary.current_month.net_savings))}
              icon={PiggyBank}
              iconColor="text-primary"
            />
            <StatCard
              title="Savings Rate"
              value={`${Number(summary.current_month.savings_rate).toFixed(1)}%`}
              icon={Percent}
              iconColor="text-accent"
            />
          </div>
        ) : null}

        {/* Charts */}
        {loading ? (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <ChartSkeleton />
            <ChartSkeleton />
          </div>
        ) : (
          <>
            {/* Trends Chart */}
            <div className="stat-card">
              <div className="flex items-center justify-between mb-6">
                <h3 className="font-display text-lg font-semibold">
                  Income vs Expenses Trend
                </h3>
                <div className="flex items-center gap-4 text-sm">
                  <div className="flex items-center gap-2">
                    <div className="w-3 h-3 rounded-full bg-success" />
                    <span className="text-muted-foreground">Income</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <div className="w-3 h-3 rounded-full bg-destructive" />
                    <span className="text-muted-foreground">Expenses</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <div className="w-3 h-3 rounded-full bg-primary" />
                    <span className="text-muted-foreground">Savings</span>
                  </div>
                </div>
              </div>
              {trends.length > 0 ? (
                <SpendingChart data={trends} />
              ) : (
                <div className="h-[300px] flex items-center justify-center text-muted-foreground">
                  No data available
                </div>
              )}
            </div>

            {/* Breakdown Charts */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Expense Breakdown */}
              <div className="stat-card">
                <h3 className="font-display text-lg font-semibold mb-6">
                  Expense Breakdown
                </h3>
                {expenseBreakdown.length > 0 ? (
                  <CategoryPieChart data={expenseBreakdown} />
                ) : (
                  <div className="h-[300px] flex items-center justify-center text-muted-foreground">
                    No expenses this month
                  </div>
                )}
              </div>

              {/* Income Breakdown */}
              <div className="stat-card">
                <h3 className="font-display text-lg font-semibold mb-6">
                  Income Breakdown
                </h3>
                {incomeBreakdown.length > 0 ? (
                  <CategoryPieChart data={incomeBreakdown} />
                ) : (
                  <div className="h-[300px] flex items-center justify-center text-muted-foreground">
                    No income this month
                  </div>
                )}
              </div>
            </div>

            {/* Top Categories Table */}
            {expenseBreakdown.length > 0 && (
              <div className="stat-card">
                <h3 className="font-display text-lg font-semibold mb-6">
                  Expense Categories Detail
                </h3>
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead>
                      <tr className="border-b border-border">
                        <th className="text-left py-3 px-4 text-sm font-medium text-muted-foreground">
                          Category
                        </th>
                        <th className="text-right py-3 px-4 text-sm font-medium text-muted-foreground">
                          Transactions
                        </th>
                        <th className="text-right py-3 px-4 text-sm font-medium text-muted-foreground">
                          Amount
                        </th>
                        <th className="text-right py-3 px-4 text-sm font-medium text-muted-foreground">
                          % of Total
                        </th>
                      </tr>
                    </thead>
                    <tbody>
                      {expenseBreakdown.map((item) => (
                        <tr
                          key={item.category_name}
                          className="border-b border-border/50 hover:bg-white/[0.02]"
                        >
                          <td className="py-3 px-4">
                            <div className="flex items-center gap-3">
                              <div
                                className="w-3 h-3 rounded-full"
                                style={{ backgroundColor: item.color }}
                              />
                              <span className="font-medium">
                                {item.category_name}
                              </span>
                            </div>
                          </td>
                          <td className="text-right py-3 px-4 text-muted-foreground">
                            {item.transaction_count}
                          </td>
                          <td className="text-right py-3 px-4 font-semibold">
                            {formatCurrency(Number(item.total_amount))}
                          </td>
                          <td className="text-right py-3 px-4">
                            <span className="px-2 py-1 rounded-full text-xs font-medium bg-secondary">
                              {Number(item.percentage).toFixed(1)}%
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </>
        )}
      </div>
    </>
  );
}
