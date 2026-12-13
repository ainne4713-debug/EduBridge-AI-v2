"use client";
import {
  Radar,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  ResponsiveContainer,
  Tooltip,
} from "recharts";
import { CategoryDetail } from "@/lib/api";

const LABELS: Record<string, string> = {
  algebra: "代數",
  calculus: "微積分",
  linear_algebra: "線性代數",
  differential_equation: "微分方程",
  engineering_mathematics: "工程數學",
  geometry: "幾何",
  statistics: "統計",
};

const MIN_CATEGORIES_FOR_CHART = 3;
const MIN_ATTEMPTS = 3;

interface AbilityChartProps {
  scores: Record<string, number>;
  categories?: Record<string, CategoryDetail>;
}

export function AbilityChart({ scores, categories }: AbilityChartProps) {
  // Only include categories with "ready" status (>= MIN_ATTEMPTS)
  const readyCategories = Object.entries(LABELS).filter(([key]) => {
    if (categories && categories[key]) {
      return categories[key].status === "ready";
    }
    // Fallback: if no categories detail, use scores presence
    return key in scores;
  });

  // If fewer than 3 ready categories, show empty state
  if (readyCategories.length < MIN_CATEGORIES_FOR_CHART) {
    return (
      <div className="space-y-4">
        <div className="text-center py-6">
          <p className="text-sm font-medium text-gray-600 mb-1">
            尚無足夠的能力資料
          </p>
          <p className="text-xs text-gray-400">
            請完成至少 {MIN_CATEGORIES_FOR_CHART}{" "}
            個不同題目類別，每個類別至少作答 {MIN_ATTEMPTS} 題，
            系統才會產生較具參考性的能力雷達圖。
          </p>
        </div>
        <div className="space-y-2">
          {Object.entries(LABELS).map(([key, label]) => {
            const detail = categories?.[key];
            const attempted = detail?.attempted_count || 0;
            return (
              <div
                key={key}
                className="flex items-center justify-between text-xs"
              >
                <span className="text-gray-600">{label}</span>
                <span
                  className={
                    attempted >= MIN_ATTEMPTS
                      ? "text-emerald-600 font-medium"
                      : "text-gray-400"
                  }
                >
                  {attempted} / {MIN_ATTEMPTS} 題
                  {attempted > 0 && attempted < MIN_ATTEMPTS && " （資料不足）"}
                  {attempted >= MIN_ATTEMPTS && " ✓"}
                </span>
              </div>
            );
          })}
        </div>
      </div>
    );
  }

  // Build chart data only from ready categories
  const data = readyCategories.map(([key, label]) => ({
    subject: label,
    value: Math.min(100, Math.max(0, scores[key] || 0)),
    fullMark: 100,
  }));

  return (
    <ResponsiveContainer width="100%" height={360}>
      <RadarChart cx="50%" cy="50%" outerRadius="70%" data={data}>
        <PolarGrid stroke="#e5e7eb" />
        <PolarAngleAxis
          dataKey="subject"
          tick={{ fontSize: 12, fill: "#6b7280" }}
        />
        <PolarRadiusAxis angle={90} domain={[0, 100]} tick={{ fontSize: 10 }} />
        <Radar
          name="能力"
          dataKey="value"
          stroke="#6366f1"
          fill="#6366f1"
          fillOpacity={0.25}
          strokeWidth={2}
        />
        <Tooltip formatter={(value) => [`${value}%`, "能力分數"]} />
      </RadarChart>
    </ResponsiveContainer>
  );
}
