"use client";

import {
  PieChart,
  Pie,
  Cell,
  ResponsiveContainer,
  Tooltip,
  Legend,
} from "recharts";
import { CategoryBreakdown } from "@/types";

interface CategoryPieChartProps {
  data: CategoryBreakdown[];
}

export function CategoryPieChart({ data }: CategoryPieChartProps) {
  const chartData = data.slice(0, 6).map((item) => ({
    name: item.category_name,
    value: Number(item.total_amount),
    color: item.color,
    percentage: Number(item.percentage),
  }));

  return (
    <ResponsiveContainer width="100%" height={300}>
      <PieChart>
        <Pie
          data={chartData}
          cx="50%"
          cy="50%"
          innerRadius={60}
          outerRadius={100}
          paddingAngle={2}
          dataKey="value"
        >
          {chartData.map((entry, index) => (
            <Cell key={`cell-${index}`} fill={entry.color} />
          ))}
        </Pie>
        <Tooltip
          contentStyle={{
            backgroundColor: "#141416",
            border: "1px solid #27272a",
            borderRadius: "12px",
            boxShadow: "0 4px 20px rgba(0,0,0,0.3)",
          }}
          formatter={(value: number, name: string) => [
            `PKR ${value.toLocaleString()}`,
            name,
          ]}
        />
        <Legend
          verticalAlign="middle"
          align="right"
          layout="vertical"
          iconType="circle"
          iconSize={8}
          formatter={(value, entry: any) => (
            <span style={{ color: "#a1a1aa", fontSize: "12px" }}>
              {value} ({entry.payload.percentage.toFixed(0)}%)
            </span>
          )}
        />
      </PieChart>
    </ResponsiveContainer>
  );
}
