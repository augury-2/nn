"use client";

import React from "react";
import {
  BarChart as RechartsBarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
  Cell,
} from "recharts";

interface BarChartProps {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  data: any[];
  xKey: string;
  yKey: string;
  yLabel?: string;
  color?: string;
  colors?: string[];
  height?: number;
  formatValue?: (value: number) => string;
}

const DEFAULT_COLORS = ["#2563eb", "#10b981", "#f59e0b", "#f43f5e", "#8b5cf6", "#06b6d4"];

export function BarChart({
  data,
  xKey,
  yKey,
  yLabel,
  color,
  colors,
  height = 300,
  formatValue,
}: BarChartProps) {
  const formatter = formatValue || ((v: number) => v.toLocaleString());
  const useMultipleColors = colors || (!color && data.length <= 10);
  const barColors = colors || DEFAULT_COLORS;

  return (
    <ResponsiveContainer width="100%" height={height}>
      <RechartsBarChart data={data} margin={{ top: 5, right: 20, left: 10, bottom: 5 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
        <XAxis
          dataKey={xKey}
          tick={{ fontSize: 12, fill: "#64748b" }}
          tickLine={false}
          axisLine={{ stroke: "#e2e8f0" }}
        />
        <YAxis
          tick={{ fontSize: 12, fill: "#64748b" }}
          tickLine={false}
          axisLine={{ stroke: "#e2e8f0" }}
          tickFormatter={(v) => formatter(v)}
        />
        <Tooltip
          contentStyle={{
            backgroundColor: "#fff",
            border: "1px solid #e2e8f0",
            borderRadius: "8px",
            fontSize: "12px",
          }}
          formatter={(value: number) => [formatter(value), yLabel || yKey]}
          labelStyle={{ color: "#374151", fontWeight: 600 }}
        />
        <Legend wrapperStyle={{ fontSize: "12px" }} />
        <Bar dataKey={yKey} radius={[4, 4, 0, 0]} name={yLabel || yKey}>
          {useMultipleColors
            ? data.map((_, index) => (
                <Cell key={`cell-${index}`} fill={barColors[index % barColors.length]} />
              ))
            : null}
        </Bar>
      </RechartsBarChart>
    </ResponsiveContainer>
  );
}
