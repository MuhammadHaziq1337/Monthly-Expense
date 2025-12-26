"use client";

import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Loader2 } from "lucide-react";
import { api } from "@/lib/api";

const categorySchema = z.object({
  name: z.string().min(1, "Name is required").max(50),
  icon: z.string().default("package"),
  color: z.string().regex(/^#[0-9A-Fa-f]{6}$/, "Invalid color format"),
  type: z.enum(["fixed", "variable"]),
  transaction_type: z.enum(["expense", "income", "both"]),
});

type CategoryFormData = z.infer<typeof categorySchema>;

const COLORS = [
  "#EF4444", "#F97316", "#F59E0B", "#84CC16", "#22C55E",
  "#14B8A6", "#06B6D4", "#3B82F6", "#6366F1", "#8B5CF6",
  "#A855F7", "#D946EF", "#EC4899", "#F43F5E",
];

interface CategoryFormProps {
  onSuccess: () => void;
  onCancel: () => void;
  initialData?: Partial<CategoryFormData> & { id?: string };
}

export function CategoryForm({ onSuccess, onCancel, initialData }: CategoryFormProps) {
  const [loading, setLoading] = useState(false);
  const [selectedColor, setSelectedColor] = useState(initialData?.color || COLORS[0]);

  const {
    register,
    handleSubmit,
    setValue,
    formState: { errors },
  } = useForm<CategoryFormData>({
    resolver: zodResolver(categorySchema),
    defaultValues: {
      name: initialData?.name || "",
      icon: initialData?.icon || "package",
      color: initialData?.color || COLORS[0],
      type: initialData?.type || "variable",
      transaction_type: initialData?.transaction_type || "expense",
    },
  });

  const onSubmit = async (data: CategoryFormData) => {
    setLoading(true);
    try {
      if (initialData?.id) {
        await api.patch(`/categories/${initialData.id}`, data);
      } else {
        await api.post("/categories", data);
      }
      onSuccess();
    } catch (error) {
      console.error("Failed to save category:", error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
      {/* Name */}
      <div>
        <label htmlFor="name" className="label">
          Category Name
        </label>
        <input
          id="name"
          type="text"
          {...register("name")}
          placeholder="e.g., Gaming, Coffee"
          className="input-field"
        />
        {errors.name && (
          <p className="text-destructive text-sm mt-1">{errors.name.message}</p>
        )}
      </div>

      {/* Color */}
      <div>
        <label className="label">Color</label>
        <div className="flex flex-wrap gap-2">
          {COLORS.map((color) => (
            <button
              key={color}
              type="button"
              onClick={() => {
                setSelectedColor(color);
                setValue("color", color);
              }}
              className={`w-8 h-8 rounded-lg transition-all ${
                selectedColor === color
                  ? "ring-2 ring-offset-2 ring-offset-card ring-white scale-110"
                  : "hover:scale-105"
              }`}
              style={{ backgroundColor: color }}
            />
          ))}
        </div>
        <input type="hidden" {...register("color")} value={selectedColor} />
      </div>

      {/* Type */}
      <div>
        <label className="label">Expense Type</label>
        <div className="grid grid-cols-2 gap-2">
          <label className="flex items-center gap-3 px-4 py-3 rounded-lg border border-border cursor-pointer hover:border-muted-foreground transition-colors">
            <input
              type="radio"
              value="fixed"
              {...register("type")}
              className="w-4 h-4 accent-primary"
            />
            <div>
              <span className="font-medium">Fixed</span>
              <p className="text-xs text-muted-foreground">Rent, subscriptions</p>
            </div>
          </label>
          <label className="flex items-center gap-3 px-4 py-3 rounded-lg border border-border cursor-pointer hover:border-muted-foreground transition-colors">
            <input
              type="radio"
              value="variable"
              {...register("type")}
              className="w-4 h-4 accent-primary"
            />
            <div>
              <span className="font-medium">Variable</span>
              <p className="text-xs text-muted-foreground">Food, shopping</p>
            </div>
          </label>
        </div>
      </div>

      {/* Transaction Type */}
      <div>
        <label htmlFor="transaction_type" className="label">
          Used For
        </label>
        <select
          id="transaction_type"
          {...register("transaction_type")}
          className="select-field"
        >
          <option value="expense">Expenses only</option>
          <option value="income">Income only</option>
          <option value="both">Both</option>
        </select>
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
          ) : initialData?.id ? (
            "Update"
          ) : (
            "Create Category"
          )}
        </button>
      </div>
    </form>
  );
}
