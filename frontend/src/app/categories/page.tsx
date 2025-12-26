"use client";

import { useEffect, useState } from "react";
import { Header } from "@/components/layout/Header";
import { Modal } from "@/components/ui/Modal";
import { EmptyState } from "@/components/ui/EmptyState";
import { TableRowSkeleton } from "@/components/ui/Skeleton";
import { CategoryForm } from "@/components/forms/CategoryForm";
import { api } from "@/lib/api";
import { cn } from "@/lib/utils";
import { Category } from "@/types";
import { Plus, Tags, Pencil, Trash2, Lock } from "lucide-react";

export default function CategoriesPage() {
  const [loading, setLoading] = useState(true);
  const [categories, setCategories] = useState<Category[]>([]);
  const [showAddModal, setShowAddModal] = useState(false);
  const [editCategory, setEditCategory] = useState<Category | null>(null);
  const [deleteId, setDeleteId] = useState<string | null>(null);
  const [filter, setFilter] = useState<"all" | "expense" | "income">("all");

  const fetchCategories = async () => {
    setLoading(true);
    try {
      const params: Record<string, string> = {};
      if (filter !== "all") params.transaction_type = filter;
      const response = await api.get<{ categories: Category[] }>(
        "/categories",
        params
      );
      setCategories(response.categories);
    } catch (error) {
      console.error("Failed to fetch categories:", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCategories();
  }, [filter]);

  const handleDelete = async () => {
    if (!deleteId) return;
    try {
      await api.delete(`/categories/${deleteId}`);
      setDeleteId(null);
      fetchCategories();
    } catch (error) {
      console.error("Failed to delete category:", error);
    }
  };

  const handleSuccess = () => {
    setShowAddModal(false);
    setEditCategory(null);
    fetchCategories();
  };

  const defaultCategories = categories.filter((c) => c.is_default);
  const customCategories = categories.filter((c) => !c.is_default);

  return (
    <>
      <Header
        title="Categories"
        subtitle="Organize your transactions with custom categories"
      />

      <div className="p-8 space-y-8">
        {/* Toolbar */}
        <div className="flex items-center justify-between">
          <div className="flex gap-2">
            {(["all", "expense", "income"] as const).map((type) => (
              <button
                key={type}
                onClick={() => setFilter(type)}
                className={cn(
                  "px-4 py-2 rounded-lg font-medium transition-colors capitalize",
                  filter === type
                    ? "bg-primary text-white"
                    : "bg-secondary text-muted-foreground hover:text-foreground"
                )}
              >
                {type === "all" ? "All" : type}
              </button>
            ))}
          </div>

          <button
            onClick={() => setShowAddModal(true)}
            className="btn-primary flex items-center gap-2"
          >
            <Plus className="w-5 h-5" />
            Add Category
          </button>
        </div>

        {loading ? (
          <div className="glass rounded-xl overflow-hidden">
            {[...Array(6)].map((_, i) => (
              <TableRowSkeleton key={i} />
            ))}
          </div>
        ) : categories.length === 0 ? (
          <EmptyState
            icon={Tags}
            title="No categories found"
            description="Create custom categories to better organize your transactions"
            action={
              <button onClick={() => setShowAddModal(true)} className="btn-primary">
                Create Category
              </button>
            }
          />
        ) : (
          <>
            {/* Custom Categories */}
            {customCategories.length > 0 && (
              <div>
                <h3 className="font-display text-lg font-semibold mb-4">
                  Your Categories
                </h3>
                <div className="glass rounded-xl overflow-hidden divide-y divide-border">
                  {customCategories.map((category) => (
                    <div
                      key={category.id}
                      className="flex items-center justify-between px-6 py-4 hover:bg-white/[0.02] transition-colors"
                    >
                      <div className="flex items-center gap-4">
                        <div
                          className="w-10 h-10 rounded-lg flex items-center justify-center"
                          style={{ backgroundColor: `${category.color}20` }}
                        >
                          <div
                            className="w-4 h-4 rounded-full"
                            style={{ backgroundColor: category.color }}
                          />
                        </div>
                        <div>
                          <p className="font-medium">{category.name}</p>
                          <p className="text-sm text-muted-foreground">
                            {category.type} &middot; {category.transaction_type}
                          </p>
                        </div>
                      </div>

                      <div className="flex items-center gap-2">
                        <button
                          onClick={() => setEditCategory(category)}
                          className="p-2 rounded-lg hover:bg-white/5 transition-colors"
                        >
                          <Pencil className="w-4 h-4 text-muted-foreground" />
                        </button>
                        <button
                          onClick={() => setDeleteId(category.id)}
                          className="p-2 rounded-lg hover:bg-destructive/10 transition-colors"
                        >
                          <Trash2 className="w-4 h-4 text-destructive" />
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Default Categories */}
            {defaultCategories.length > 0 && (
              <div>
                <div className="flex items-center gap-2 mb-4">
                  <h3 className="font-display text-lg font-semibold">
                    Default Categories
                  </h3>
                  <Lock className="w-4 h-4 text-muted-foreground" />
                </div>
                <div className="glass rounded-xl overflow-hidden">
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-px bg-border">
                    {defaultCategories.map((category) => (
                      <div
                        key={category.id}
                        className="flex items-center gap-3 px-4 py-3 bg-card"
                      >
                        <div
                          className="w-8 h-8 rounded-lg flex items-center justify-center"
                          style={{ backgroundColor: `${category.color}20` }}
                        >
                          <div
                            className="w-3 h-3 rounded-full"
                            style={{ backgroundColor: category.color }}
                          />
                        </div>
                        <div>
                          <p className="font-medium text-sm">{category.name}</p>
                          <p className="text-xs text-muted-foreground">
                            {category.type}
                          </p>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            )}
          </>
        )}
      </div>

      {/* Add/Edit Modal */}
      <Modal
        isOpen={showAddModal || !!editCategory}
        onClose={() => {
          setShowAddModal(false);
          setEditCategory(null);
        }}
        title={editCategory ? "Edit Category" : "Create Category"}
      >
        <CategoryForm
          onSuccess={handleSuccess}
          onCancel={() => {
            setShowAddModal(false);
            setEditCategory(null);
          }}
          initialData={
            editCategory
              ? {
                  id: editCategory.id,
                  name: editCategory.name,
                  icon: editCategory.icon,
                  color: editCategory.color,
                  type: editCategory.type,
                  transaction_type: editCategory.transaction_type,
                }
              : undefined
          }
        />
      </Modal>

      {/* Delete Confirmation */}
      <Modal
        isOpen={!!deleteId}
        onClose={() => setDeleteId(null)}
        title="Delete Category"
        size="sm"
      >
        <div className="text-center">
          <p className="text-muted-foreground mb-6">
            Are you sure you want to delete this category? Transactions using this
            category will be marked as uncategorized.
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
