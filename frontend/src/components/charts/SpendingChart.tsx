"use client";

import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import { SpendingTrend } from "@/types";
import { format, parseISO } from "date-fns";

interface SpendingChartProps {
  data: SpendingTrend[];
}

export function SpendingChart({ data }: SpendingChartProps) {
  const chartData = data.map((item) => ({
    ...item,
    month: format(parseISO(item.month), "MMM"),
    income: Number(item.income),
    expenses: Number(item.expenses),
    savings: Number(item.savings),
  }));

  return (
    <ResponsiveContainer width="100%" height={300}>
      <LineChart data={chartData} margin={{ top: 5, right: 5, left: 0, bottom: 5 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
        <XAxis
          dataKey="month"
          stroke="#71717a"
          fontSize={12}
          tickLine={false}
          axisLine={false}
        />
        <YAxis
          stroke="#71717a"
          fontSize={12}
          tickLine={false}
          axisLine={false}
          tickFormatter={(value) => `${(value / 1000).toFixed(0)}k`}
        />
        <Tooltip
          contentStyle={{
            backgroundColor: "#141416",
            border: "1px solid #27272a",
            borderRadius: "12px",
            boxShadow: "0 4px 20px rgba(0,0,0,0.3)",
          }}
          labelStyle={{ color: "#fafafa", fontWeight: 600 }}
          formatter={(value: number) => [`PKR ${value.toLocaleString()}`, ""]}
        />
        <Legend
          verticalAlign="top"
          height={36}
          iconType="circle"
          iconSize={8}
          formatter={(value) => (
            <span style={{ color: "#a1a1aa", fontSize: "12px" }}>{value}</span>
          )}
        />
        <Line
          type="monotone"
          dataKey="income"
          stroke="#22c55e"
          strokeWidth={2}
          dot={{ r: 4, fill: "#22c55e" }}
          activeDot={{ r: 6 }}
          name="Income"
        />
        <Line
          type="monotone"
          dataKey="expenses"
          stroke="#ef4444"
          strokeWidth={2}
          dot={{ r: 4, fill: "#ef4444" }}
          activeDot={{ r: 6 }}
          name="Expenses"
        />
        <Line
          type="monotone"
          dataKey="savings"
          stroke="#6366f1"
          strokeWidth={2}
          dot={{ r: 4, fill: "#6366f1" }}
          activeDot={{ r: 6 }}
          name="Savings"
        />
      </LineChart>
    </ResponsiveContainer>
  );
}
