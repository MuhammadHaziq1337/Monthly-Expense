"use client";

import { useEffect, useState } from "react";
import { Header } from "@/components/layout/Header";
import { Modal } from "@/components/ui/Modal";
import { EmptyState } from "@/components/ui/EmptyState";
import { TableRowSkeleton } from "@/components/ui/Skeleton";
import { TransactionForm } from "@/components/forms/TransactionForm";
import { api } from "@/lib/api";
import { formatCurrency, formatDate, cn } from "@/lib/utils";
import { Transaction, PaginatedResponse, Category } from "@/types";
import {
  Plus,
  Receipt,
  Search,
  Filter,
  ChevronLeft,
  ChevronRight,
  Pencil,
  Trash2,
  TrendingUp,
  TrendingDown,
} from "lucide-react";

export default function TransactionsPage() {
  const [loading, setLoading] = useState(true);
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [pagination, setPagination] = useState({
    page: 1,
    pageSize: 10,
    total: 0,
    totalPages: 1,
  });
  const [filters, setFilters] = useState({
    type: "",
    category_id: "",
    search: "",
  });
  const [showAddModal, setShowAddModal] = useState(false);
  const [editTransaction, setEditTransaction] = useState<Transaction | null>(null);
  const [deleteId, setDeleteId] = useState<string | null>(null);

  const fetchTransactions = async () => {
    setLoading(true);
    try {
      const params: Record<string, string> = {
        page: pagination.page.toString(),
        page_size: pagination.pageSize.toString(),
      };
      if (filters.type) params.type = filters.type;
      if (filters.category_id) params.category_id = filters.category_id;

      const response = await api.get<PaginatedResponse<Transaction>>(
        "/transactions",
        params
      );
      setTransactions(response.transactions);
      setPagination((prev) => ({
        ...prev,
        total: response.total,
        totalPages: response.total_pages,
      }));
    } catch (error) {
      console.error("Failed to fetch transactions:", error);
    } finally {
      setLoading(false);
    }
  };

  const fetchCategories = async () => {
    try {
      const response = await api.get<{ categories: Category[] }>("/categories");
      setCategories(response.categories);
    } catch (error) {
      console.error("Failed to fetch categories:", error);
    }
  };

  useEffect(() => {
    fetchCategories();
  }, []);

  useEffect(() => {
    fetchTransactions();
  }, [pagination.page, filters.type, filters.category_id]);

  const handleDelete = async () => {
    if (!deleteId) return;
    try {
      await api.delete(`/transactions/${deleteId}`);
      setDeleteId(null);
      fetchTransactions();
    } catch (error) {
      console.error("Failed to delete transaction:", error);
    }
  };

  const handleSuccess = () => {
    setShowAddModal(false);
    setEditTransaction(null);
    fetchTransactions();
  };

  return (
    <>
      <Header title="Transactions" subtitle="Manage your income and expenses" />

      <div className="p-8">
        {/* Toolbar */}
        <div className="flex flex-col md:flex-row gap-4 mb-6">
          {/* Search */}
          <div className="relative flex-1">
            <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-muted-foreground" />
            <input
              type="text"
              placeholder="Search transactions..."
              value={filters.search}
              onChange={(e) => setFilters({ ...filters, search: e.target.value })}
              className="input-field pl-12"
            />
          </div>

          {/* Filters */}
          <div className="flex gap-3">
            <select
              value={filters.type}
              onChange={(e) => {
                setFilters({ ...filters, type: e.target.value });
                setPagination((prev) => ({ ...prev, page: 1 }));
              }}
              className="select-field w-40"
            >
              <option value="">All Types</option>
              <option value="expense">Expenses</option>
              <option value="income">Income</option>
            </select>

            <select
              value={filters.category_id}
              onChange={(e) => {
                setFilters({ ...filters, category_id: e.target.value });
                setPagination((prev) => ({ ...prev, page: 1 }));
              }}
              className="select-field w-48"
            >
              <option value="">All Categories</option>
              {categories.map((cat) => (
                <option key={cat.id} value={cat.id}>
                  {cat.name}
                </option>
              ))}
            </select>

            <button
              onClick={() => setShowAddModal(true)}
              className="btn-primary flex items-center gap-2"
            >
              <Plus className="w-5 h-5" />
              <span className="hidden md:inline">Add Transaction</span>
            </button>
          </div>
        </div>

        {/* Transactions Table */}
        <div className="glass rounded-xl overflow-hidden">
          {loading ? (
            <div>
              {[...Array(5)].map((_, i) => (
                <TableRowSkeleton key={i} />
              ))}
            </div>
          ) : transactions.length === 0 ? (
            <EmptyState
              icon={Receipt}
              title="No transactions found"
              description="Start tracking your finances by adding your first transaction"
              action={
                <button
                  onClick={() => setShowAddModal(true)}
                  className="btn-primary"
                >
                  Add Transaction
                </button>
              }
            />
          ) : (
            <>
              {/* Table Header */}
              <div className="hidden md:grid grid-cols-12 gap-4 px-6 py-4 border-b border-border text-sm font-medium text-muted-foreground">
                <div className="col-span-4">Description</div>
                <div className="col-span-2">Category</div>
                <div className="col-span-2">Date</div>
                <div className="col-span-2 text-right">Amount</div>
                <div className="col-span-2 text-right">Actions</div>
              </div>

              {/* Table Body */}
              <div className="divide-y divide-border">
                {transactions.map((transaction) => (
                  <div
                    key={transaction.id}
                    className="grid grid-cols-1 md:grid-cols-12 gap-2 md:gap-4 px-6 py-4 hover:bg-white/[0.02] transition-colors"
                  >
                    {/* Description */}
                    <div className="col-span-4 flex items-center gap-3">
                      <div
                        className={cn(
                          "w-10 h-10 rounded-lg flex items-center justify-center flex-shrink-0",
                          transaction.type === "income"
                            ? "bg-success/10"
                            : "bg-destructive/10"
                        )}
                      >
                        {transaction.type === "income" ? (
                          <TrendingUp className="w-5 h-5 text-success" />
                        ) : (
                          <TrendingDown className="w-5 h-5 text-destructive" />
                        )}
                      </div>
                      <div>
                        <p className="font-medium">
                          {transaction.description || transaction.category_name}
                        </p>
                        <p className="text-sm text-muted-foreground md:hidden">
                          {transaction.category_name}
                        </p>
                      </div>
                    </div>

                    {/* Category */}
                    <div className="col-span-2 hidden md:flex items-center">
                      <span
                        className="px-3 py-1 rounded-full text-xs font-medium"
                        style={{
                          backgroundColor: `${transaction.category_color}20`,
                          color: transaction.category_color || "#6B7280",
                        }}
                      >
                        {transaction.category_name}
                      </span>
                    </div>

                    {/* Date */}
                    <div className="col-span-2 hidden md:flex items-center text-muted-foreground">
                      {formatDate(transaction.transaction_date)}
                    </div>

                    {/* Amount */}
                    <div className="col-span-2 flex items-center justify-end md:justify-end">
                      <span
                        className={cn(
                          "font-semibold",
                          transaction.type === "income"
                            ? "text-success"
                            : "text-foreground"
                        )}
                      >
                        {transaction.type === "income" ? "+" : "-"}
                        {formatCurrency(Number(transaction.amount))}
                      </span>
                    </div>

                    {/* Actions */}
                    <div className="col-span-2 flex items-center justify-end gap-2">
                      <button
                        onClick={() => setEditTransaction(transaction)}
                        className="p-2 rounded-lg hover:bg-white/5 transition-colors"
                      >
                        <Pencil className="w-4 h-4 text-muted-foreground" />
                      </button>
                      <button
                        onClick={() => setDeleteId(transaction.id)}
                        className="p-2 rounded-lg hover:bg-destructive/10 transition-colors"
                      >
                        <Trash2 className="w-4 h-4 text-destructive" />
                      </button>
                    </div>
                  </div>
                ))}
              </div>

              {/* Pagination */}
              <div className="flex items-center justify-between px-6 py-4 border-t border-border">
                <p className="text-sm text-muted-foreground">
                  Showing {(pagination.page - 1) * pagination.pageSize + 1} to{" "}
                  {Math.min(pagination.page * pagination.pageSize, pagination.total)}{" "}
                  of {pagination.total} transactions
                </p>
                <div className="flex items-center gap-2">
                  <button
                    onClick={() =>
                      setPagination((prev) => ({ ...prev, page: prev.page - 1 }))
                    }
                    disabled={pagination.page === 1}
                    className="p-2 rounded-lg hover:bg-white/5 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                  >
                    <ChevronLeft className="w-5 h-5" />
                  </button>
                  <span className="text-sm font-medium px-3">
                    {pagination.page} / {pagination.totalPages}
                  </span>
                  <button
                    onClick={() =>
                      setPagination((prev) => ({ ...prev, page: prev.page + 1 }))
                    }
                    disabled={pagination.page === pagination.totalPages}
                    className="p-2 rounded-lg hover:bg-white/5 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                  >
                    <ChevronRight className="w-5 h-5" />
                  </button>
                </div>
              </div>
            </>
          )}
        </div>
      </div>

      {/* Add/Edit Modal */}
      <Modal
        isOpen={showAddModal || !!editTransaction}
        onClose={() => {
          setShowAddModal(false);
          setEditTransaction(null);
        }}
        title={editTransaction ? "Edit Transaction" : "Add Transaction"}
      >
        <TransactionForm
          onSuccess={handleSuccess}
          onCancel={() => {
            setShowAddModal(false);
            setEditTransaction(null);
          }}
          initialData={
            editTransaction
              ? {
                  id: editTransaction.id,
                  category_id: editTransaction.category_id,
                  amount: Number(editTransaction.amount),
                  type: editTransaction.type,
                  description: editTransaction.description || "",
                  transaction_date: editTransaction.transaction_date,
                }
              : undefined
          }
        />
      </Modal>

      {/* Delete Confirmation */}
      <Modal
        isOpen={!!deleteId}
        onClose={() => setDeleteId(null)}
        title="Delete Transaction"
        size="sm"
      >
        <div className="text-center">
          <p className="text-muted-foreground mb-6">
            Are you sure you want to delete this transaction? This action cannot be
            undone.
          </p>
          <div className="flex gap-3">
            <button
              onClick={() => setDeleteId(null)}
              className="btn-secondary flex-1"
            >
              Cancel
            </button>
            <button
              onClick={handleDelete}
              className="flex-1 bg-destructive hover:bg-destructive/90 text-white font-medium px-4 py-2 rounded-lg transition-colors"
            >
              Delete
            </button>
          </div>
        </div>
      </Modal>
    </>
  );
}
