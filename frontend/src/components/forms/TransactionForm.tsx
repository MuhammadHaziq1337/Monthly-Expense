"use client";

import { useState, useEffect } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Loader2 } from "lucide-react";
import { api } from "@/lib/api";
import { Category } from "@/types";

const transactionSchema = z.object({
  category_id: z.string().min(1, "Category is required"),
  amount: z.number().positive("Amount must be positive"),
  type: z.enum(["expense", "income"]),
  description: z.string().optional(),
  transaction_date: z.string(),
});

type TransactionFormData = z.infer<typeof transactionSchema>;

interface TransactionFormProps {
  onSuccess: () => void;
  onCancel: () => void;
  initialData?: Partial<TransactionFormData> & { id?: string };
}

export function TransactionForm({
  onSuccess,
  onCancel,
  initialData,
}: TransactionFormProps) {
  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(false);
  const [loadingCategories, setLoadingCategories] = useState(true);

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors },
  } = useForm<TransactionFormData>({
    resolver: zodResolver(transactionSchema),
    defaultValues: {
      type: initialData?.type || "expense",
      transaction_date:
        initialData?.transaction_date || new Date().toISOString().split("T")[0],
      category_id: initialData?.category_id || "",
      amount: initialData?.amount || undefined,
      description: initialData?.description || "",
    },
  });

  const transactionType = watch("type");

  useEffect(() => {
    const fetchCategories = async () => {
      try {
        const response = await api.get<{ categories: Category[] }>(
          "/categories",
          { transaction_type: transactionType }
        );
        setCategories(response.categories);
      } catch (error) {
        console.error("Failed to fetch categories:", error);
      } finally {
        setLoadingCategories(false);
      }
    };
    fetchCategories();
  }, [transactionType]);

  const onSubmit = async (data: TransactionFormData) => {
    setLoading(true);
    try {
      if (initialData?.id) {
        await api.patch(`/transactions/${initialData.id}`, data);
      } else {
        await api.post("/transactions", data);
      }
      onSuccess();
    } catch (error) {
      console.error("Failed to save transaction:", error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
      {/* Type Toggle */}
      <div>
        <label className="label">Type</label>
        <div className="grid grid-cols-2 gap-2">
          <label
            className={`flex items-center justify-center px-4 py-3 rounded-lg border cursor-pointer transition-all ${
              transactionType === "expense"
                ? "border-destructive bg-destructive/10 text-destructive"
                : "border-border hover:border-muted-foreground"
            }`}
          >
            <input
              type="radio"
              value="expense"
              {...register("type")}
              className="sr-only"
            />
            <span className="font-medium">Expense</span>
          </label>
          <label
            className={`flex items-center justify-center px-4 py-3 rounded-lg border cursor-pointer transition-all ${
              transactionType === "income"
                ? "border-success bg-success/10 text-success"
                : "border-border hover:border-muted-foreground"
            }`}
          >
            <input
              type="radio"
              value="income"
              {...register("type")}
              className="sr-only"
            />
            <span className="font-medium">Income</span>
          </label>
        </div>
      </div>

      {/* Amount */}
      <div>
        <label htmlFor="amount" className="label">
          Amount (PKR)
        </label>
        <input
          id="amount"
          type="number"
          step="0.01"
          {...register("amount", { valueAsNumber: true })}
          placeholder="0.00"
          className="input-field"
        />
        {errors.amount && (
          <p className="text-destructive text-sm mt-1">{errors.amount.message}</p>
        )}
      </div>

      {/* Category */}
      <div>
        <label htmlFor="category_id" className="label">
          Category
        </label>
        <select
          id="category_id"
          {...register("category_id")}
          className="select-field"
          disabled={loadingCategories}
        >
          <option value="">Select a category</option>
          {categories.map((category) => (
            <option key={category.id} value={category.id}>
              {category.name}
            </option>
          ))}
        </select>
        {errors.category_id && (
          <p className="text-destructive text-sm mt-1">
            {errors.category_id.message}
          </p>
        )}
      </div>

      {/* Date */}
      <div>
        <label htmlFor="transaction_date" className="label">
          Date
        </label>
        <input
          id="transaction_date"
          type="date"
          {...register("transaction_date")}
          className="input-field"
        />
      </div>

      {/* Description */}
      <div>
        <label htmlFor="description" className="label">
          Description (Optional)
        </label>
        <input
          id="description"
          type="text"
          {...register("description")}
          placeholder="What was this for?"
          className="input-field"
        />
      </div>

      {/* Actions */}
      <div className="flex gap-3 pt-4">
        <button
          type="button"
          onClick={onCancel}
          className="btn-secondary flex-1"
        >
          Cancel
        </button>
        <button
          type="submit"
          disabled={loading}
          className="btn-primary flex-1 flex items-center justify-center gap-2"
        >
          {loading ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin" />
              Saving...
            </>
          ) : initialData?.id ? (
            "Update"
          ) : (
            "Add Transaction"
          )}
        </button>
      </div>
    </form>
  );
}
