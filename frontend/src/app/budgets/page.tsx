"use client";

import { useEffect, useState } from "react";
import { Header } from "@/components/layout/Header";
import { Modal } from "@/components/ui/Modal";
import { EmptyState } from "@/components/ui/EmptyState";
import { ProgressBar } from "@/components/ui/ProgressBar";
import { StatCardSkeleton } from "@/components/ui/Skeleton";
import { BudgetForm } from "@/components/forms/BudgetForm";
import { api } from "@/lib/api";
import { formatCurrency, formatMonth, cn, getMonthStart } from "@/lib/utils";
import { BudgetVsActual } from "@/types";
import {
  Plus,
  Target,
  AlertTriangle,
  CheckCircle,
  ChevronLeft,
  ChevronRight,
  Copy,
} from "lucide-react";

export default function BudgetsPage() {
  const [loading, setLoading] = useState(true);
  const [budgets, setBudgets] = useState<BudgetVsActual[]>([]);
  const [totals, setTotals] = useState({
    budgeted: 0,
    spent: 0,
    remaining: 0,
  });
  const [currentMonth, setCurrentMonth] = useState(new Date());
  const [showAddModal, setShowAddModal] = useState(false);
  const [copying, setCopying] = useState(false);

  const fetchBudgets = async () => {
    setLoading(true);
    try {
      const monthStr = getMonthStart(currentMonth);
      const response = await api.get<{
        items: BudgetVsActual[];
        total_budgeted: number;
        total_spent: number;
        total_remaining: number;
      }>("/budgets/vs-actual", { month: monthStr });
      setBudgets(response.items);
      setTotals({
        budgeted: Number(response.total_budgeted),
        spent: Number(response.total_spent),
        remaining: Number(response.total_remaining),
      });
    } catch (error) {
      console.error("Failed to fetch budgets:", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchBudgets();
  }, [currentMonth]);

  const handlePrevMonth = () => {
    setCurrentMonth(new Date(currentMonth.setMonth(currentMonth.getMonth() - 1)));
  };

  const handleNextMonth = () => {
    setCurrentMonth(new Date(currentMonth.setMonth(currentMonth.getMonth() + 1)));
  };

  const handleCopyBudgets = async () => {
    setCopying(true);
    try {
      const prevMonth = new Date(currentMonth);
      prevMonth.setMonth(prevMonth.getMonth() - 1);
      await api.post("/budgets/copy", {
        source_month: getMonthStart(prevMonth),
        target_month: getMonthStart(currentMonth),
      });
      fetchBudgets();
    } catch (error) {
      console.error("Failed to copy budgets:", error);
    } finally {
      setCopying(false);
    }
  };

  const handleSuccess = () => {
    setShowAddModal(false);
    fetchBudgets();
  };

  const overallPercentage =
    totals.budgeted > 0 ? (totals.spent / totals.budgeted) * 100 : 0;

  return (
    <>
      <Header
        title="Budgets"
        subtitle="Set and track your monthly spending limits"
      />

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

          <div className="flex gap-3">
            <button
              onClick={handleCopyBudgets}
              disabled={copying}
              className="btn-secondary flex items-center gap-2"
            >
              <Copy className="w-4 h-4" />
              Copy from Last Month
            </button>
            <button
              onClick={() => setShowAddModal(true)}
              className="btn-primary flex items-center gap-2"
            >
              <Plus className="w-5 h-5" />
              Set Budget
            </button>
          </div>
        </div>

        {/* Overall Progress */}
        {!loading && budgets.length > 0 && (
          <div className="stat-card">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h3 className="font-display text-lg font-semibold">
                  Total Budget Progress
                </h3>
                <p className="text-muted-foreground text-sm">
                  {formatCurrency(totals.spent)} of {formatCurrency(totals.budgeted)}{" "}
                  spent
                </p>
              </div>
              <div
                className={cn(
                  "px-4 py-2 rounded-full font-semibold",
                  totals.remaining >= 0
                    ? "bg-success/10 text-success"
                    : "bg-destructive/10 text-destructive"
                )}
              >
                {totals.remaining >= 0
                  ? `${formatCurrency(totals.remaining)} remaining`
                  : `${formatCurrency(Math.abs(totals.remaining))} over`}
              </div>
            </div>
            <ProgressBar
              value={totals.spent}
              max={totals.budgeted}
              size="lg"
              showLabel
            />
          </div>
        )}

        {/* Budgets Grid */}
        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {[...Array(6)].map((_, i) => (
              <StatCardSkeleton key={i} />
            ))}
          </div>
        ) : budgets.length === 0 ? (
          <EmptyState
            icon={Target}
            title="No budgets set"
            description="Start by setting monthly budgets for your expense categories"
            action={
              <button onClick={() => setShowAddModal(true)} className="btn-primary">
                Set Your First Budget
              </button>
            }
          />
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {budgets.map((budget) => (
              <div
                key={budget.category_id}
                className={cn(
                  "stat-card",
                  budget.is_overspent && "border-destructive/30"
                )}
              >
                <div className="flex items-start justify-between mb-4">
                  <div className="flex items-center gap-3">
                    <div
                      className="w-10 h-10 rounded-lg flex items-center justify-center"
                      style={{ backgroundColor: `${budget.color}20` }}
                    >
                      <div
                        className="w-4 h-4 rounded-full"
                        style={{ backgroundColor: budget.color }}
                      />
                    </div>
                    <div>
                      <p className="font-semibold">{budget.category_name}</p>
                      <p className="text-sm text-muted-foreground">
                        {formatCurrency(Number(budget.spent_amount))} /{" "}
                        {formatCurrency(Number(budget.budget_amount))}
                      </p>
                    </div>
                  </div>
                  {budget.is_overspent ? (
                    <AlertTriangle className="w-5 h-5 text-destructive" />
                  ) : Number(budget.percentage_used) >= 80 ? (
                    <AlertTriangle className="w-5 h-5 text-warning" />
                  ) : (
                    <CheckCircle className="w-5 h-5 text-success" />
                  )}
                </div>

                <ProgressBar
                  value={Number(budget.spent_amount)}
                  max={Number(budget.budget_amount)}
                  size="md"
                />

                <div className="flex justify-between mt-3 text-sm">
                  <span className="text-muted-foreground">
                    {Number(budget.percentage_used).toFixed(0)}% used
                  </span>
                  <span
                    className={cn(
                      "font-medium",
                      budget.is_overspent ? "text-destructive" : "text-success"
                    )}
                  >
                    {Number(budget.remaining) >= 0
                      ? `${formatCurrency(Number(budget.remaining))} left`
                      : `${formatCurrency(Math.abs(Number(budget.remaining)))} over`}
                  </span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Add Budget Modal */}
      <Modal
        isOpen={showAddModal}
        onClose={() => setShowAddModal(false)}
        title="Set Budget"
      >
        <BudgetForm
          onSuccess={handleSuccess}
          onCancel={() => setShowAddModal(false)}
          initialData={{ month: getMonthStart(currentMonth) }}
        />
      </Modal>
    </>
  );
}
