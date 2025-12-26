"use client";

import { useState, useEffect } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Loader2 } from "lucide-react";
import { api } from "@/lib/api";
import { Category } from "@/types";
import { getMonthStart } from "@/lib/utils";

const budgetSchema = z.object({
  category_id: z.string().min(1, "Category is required"),
  amount: z.number().min(0, "Amount cannot be negative"),
  month: z.string(),
});

type BudgetFormData = z.infer<typeof budgetSchema>;

interface BudgetFormProps {
  onSuccess: () => void;
  onCancel: () => void;
  initialData?: Partial<BudgetFormData> & { id?: string };
}

export function BudgetForm({ onSuccess, onCancel, initialData }: BudgetFormProps) {
  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(false);
  const [loadingCategories, setLoadingCategories] = useState(true);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<BudgetFormData>({
    resolver: zodResolver(budgetSchema),
    defaultValues: {
      month: initialData?.month || getMonthStart(),
      category_id: initialData?.category_id || "",
      amount: initialData?.amount || undefined,
    },
  });

  useEffect(() => {
    const fetchCategories = async () => {
      try {
        const response = await api.get<{ categories: Category[] }>(
          "/categories",
          { transaction_type: "expense" }
        );
        setCategories(response.categories);
      } catch (error) {
        console.error("Failed to fetch categories:", error);
      } finally {
        setLoadingCategories(false);
      }
    };
    fetchCategories();
  }, []);

  const onSubmit = async (data: BudgetFormData) => {
    setLoading(true);
    try {
      await api.post("/budgets", data);
      onSuccess();
    } catch (error) {
      console.error("Failed to save budget:", error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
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

      {/* Amount */}
      <div>
        <label htmlFor="amount" className="label">
          Budget Amount (PKR)
        </label>
        <input
          id="amount"
          type="number"
          step="0.01"
          {...register("amount", { valueAsNumber: true })}
          placeholder="50,000"
          className="input-field"
        />
        {errors.amount && (
          <p className="text-destructive text-sm mt-1">{errors.amount.message}</p>
        )}
      </div>

      {/* Month */}
      <div>
        <label htmlFor="month" className="label">
          Month
        </label>
        <input
          id="month"
          type="date"
          {...register("month")}
          className="input-field"
        />
      </div>

      {/* Actions */}
      <div className="flex gap-3 pt-4">
        <button type="button" onClick={onCancel} className="btn-secondary flex-1">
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
          ) : (
            "Set Budget"
          )}
        </button>
      </div>
    </form>
  );
}
