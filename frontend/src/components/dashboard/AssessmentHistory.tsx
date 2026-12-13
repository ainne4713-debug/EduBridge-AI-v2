"use client";
import { studentFetch } from "@/lib/student";
import { useState, useEffect } from "react";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { ChevronDown, ChevronUp, Clock, TrendingUp } from "lucide-react";

const API_BASE =
  process.env.NEXT_PUBLIC_API_URL !== undefined
    ? process.env.NEXT_PUBLIC_API_URL
    : "http://127.0.0.1:8136";

const DIM_LABELS: Record<string, { name: string; color: string }> = {
  R: { name: "實用型", color: "#2563eb" },
  I: { name: "研究型", color: "#7c3aed" },
  A: { name: "藝術型", color: "#ec4899" },
  S: { name: "社會型", color: "#10b981" },
  E: { name: "企業型", color: "#f59e0b" },
  C: { name: "事務型", color: "#6b7280" },
};

interface HistoryRecord {
  id: number;
  score_r: number;
  score_i: number;
  score_a: number;
  score_s: number;
  score_e: number;
  score_c: number;
  holland_code: string;
  created_at: string;
}

interface Analysis {
  holland_code: string;
  primary_type: { key: string; name: string; en: string; description: string };
  secondary_type: {
    key: string;
    name: string;
    en: string;
    description: string;
  };
  tertiary_type: { key: string; name: string; en: string; description: string };
  scores_normalized: Record<string, number>;
  personality_traits: string[];
  suitable_fields: string[];
  learning_style: string;
  study_recommendations: string[];
  career_directions: string[];
  strengths: string[];
  growth_areas: string[];
  interpersonal_style?: string;
  challenges?: string;
  combination_insight?: string;
  famous_examples?: string[];
  total_assessments: number;
  record_id: number;
  created_at: string;
}

export function AssessmentHistory() {
  const [records, setRecords] = useState<HistoryRecord[]>([]);
  const [expandedId, setExpandedId] = useState<number | null>(null);
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    studentFetch(`${API_BASE}/api/assessment/history`)
      .then((r) => r.json())
      .then((data) => {
        if (Array.isArray(data)) setRecords(data);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const toggleExpand = async (id: number) => {
    if (expandedId === id) {
      setExpandedId(null);
      setAnalysis(null);
      return;
    }
    setExpandedId(id);
    setAnalysis(null);
    try {
      const r = await studentFetch(`${API_BASE}/api/assessment/${id}/analysis`);
      const data = await r.json();
      if (!data.error) setAnalysis(data);
    } catch {}
  };

  if (loading) return null;
  if (records.length === 0) return null;

  return (
    <div className="space-y-4">
      <div className="flex items-center gap-2 mb-2">
        <Clock className="w-5 h-5 text-gray-500" />
        <h2 className="text-lg font-semibold text-gray-800">歷次測驗紀錄</h2>
        <Badge variant="info">{records.length} 次</Badge>
      </div>

      {records.length > 1 && (
        <Card className="bg-blue-50 border-blue-100 p-4">
          <div className="flex items-center gap-2 text-sm text-blue-700">
            <TrendingUp className="w-4 h-4" />
            <span>
              你已完成 {records.length} 次測驗，系統追蹤你的興趣變化趨勢。
            </span>
          </div>
        </Card>
      )}

      {records.map((record, index) => {
        const isExpanded = expandedId === record.id;
        const date = new Date(record.created_at);
        const scores = {
          R: record.score_r,
          I: record.score_i,
          A: record.score_a,
          S: record.score_s,
          E: record.score_e,
          C: record.score_c,
        };
        const sorted = Object.entries(scores).sort((a, b) => b[1] - a[1]);
        const top3 = sorted.slice(0, 3);

        return (
          <Card key={record.id} className="p-0 overflow-hidden">
            {/* Header - clickable */}
            <button
              onClick={() => toggleExpand(record.id)}
              className="w-full p-5 flex items-center gap-4 hover:bg-gray-50 transition-colors text-left"
            >
              <div className="flex-shrink-0 w-10 h-10 bg-indigo-100 text-indigo-700 rounded-full flex items-center justify-center font-bold text-sm">
                #{records.length - index}
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-1">
                  <span className="font-semibold text-gray-800">
                    Holland Code: {record.holland_code}
                  </span>
                  <Badge variant="purple">
                    {DIM_LABELS[record.holland_code[0]]?.name ||
                      record.holland_code[0]}
                  </Badge>
                </div>
                <div className="text-xs text-gray-500">
                  {date.toLocaleDateString("zh-TW", {
                    year: "numeric",
                    month: "long",
                    day: "numeric",
                  })}{" "}
                  {date.toLocaleTimeString("zh-TW", {
                    hour: "2-digit",
                    minute: "2-digit",
                  })}
                </div>
              </div>
              <div className="hidden sm:flex gap-1">
                {top3.map(([k]) => (
                  <span
                    key={k}
                    className="w-3 h-3 rounded-full"
                    style={{ backgroundColor: DIM_LABELS[k]?.color || "#ccc" }}
                  />
                ))}
              </div>
              {isExpanded ? (
                <ChevronUp className="w-5 h-5 text-gray-400" />
              ) : (
                <ChevronDown className="w-5 h-5 text-gray-400" />
              )}
            </button>

            {/* Expanded detail */}
            {isExpanded && (
              <div className="border-t border-gray-100 p-5 space-y-5 bg-gray-50/50">
                {/* Score bars */}
                <div>
                  <h4 className="text-sm font-medium text-gray-700 mb-3">
                    各維度分數
                  </h4>
                  <div className="space-y-2">
                    {sorted.map(([k, v]) => {
                      const pct = Math.round((v / 25) * 100);
                      return (
                        <div key={k} className="flex items-center gap-3">
                          <span className="w-16 text-xs text-gray-600">
                            {DIM_LABELS[k]?.name}
                          </span>
                          <div className="flex-1 bg-gray-200 rounded-full h-2.5">
                            <div
                              className="h-2.5 rounded-full transition-all"
                              style={{
                                width: `${pct}%`,
                                backgroundColor: DIM_LABELS[k]?.color,
                              }}
                            />
                          </div>
                          <span className="w-10 text-xs text-gray-500 text-right">
                            {pct}%
                          </span>
                        </div>
                      );
                    })}
                  </div>
                </div>

                {/* Detailed analysis */}
                {analysis && analysis.record_id === record.id ? (
                  <div className="space-y-4">
                    <div>
                      <h4 className="text-sm font-medium text-gray-700 mb-2">
                        主要類型
                      </h4>
                      <div className="bg-white rounded-xl p-4 border border-gray-100">
                        <div className="flex items-center gap-2 mb-1">
                          <span
                            className="w-3 h-3 rounded-full"
                            style={{
                              backgroundColor:
                                DIM_LABELS[analysis.primary_type.key]?.color,
                            }}
                          />
                          <span className="font-semibold text-gray-800">
                            {analysis.primary_type.name}（
                            {analysis.primary_type.en}）
                          </span>
                        </div>
                        <p className="text-sm text-gray-600">
                          {analysis.primary_type.description}
                        </p>
                      </div>
                    </div>

                    <div>
                      <h4 className="text-sm font-medium text-gray-700 mb-2">
                        學習風格
                      </h4>
                      <p className="text-sm text-gray-700 bg-blue-50 rounded-xl p-3">
                        {analysis.learning_style}
                      </p>
                    </div>

                    <div>
                      <h4 className="text-sm font-medium text-gray-700 mb-2">
                        學習建議
                      </h4>
                      <ul className="space-y-1.5">
                        {analysis.study_recommendations.map((r, i) => (
                          <li
                            key={i}
                            className="text-sm text-gray-600 flex items-start gap-2"
                          >
                            <span className="text-indigo-500 mt-0.5">•</span>
                            {r}
                          </li>
                        ))}
                      </ul>
                    </div>

                    <div>
                      <h4 className="text-sm font-medium text-gray-700 mb-2">
                        個人優勢
                      </h4>
                      <div className="flex flex-wrap gap-1.5">
                        {analysis.strengths.map((s) => (
                          <span
                            key={s}
                            className="bg-emerald-50 text-emerald-700 px-2.5 py-1 rounded-lg text-xs"
                          >
                            {s}
                          </span>
                        ))}
                      </div>
                    </div>

                    <div>
                      <h4 className="text-sm font-medium text-gray-700 mb-2">
                        適合方向
                      </h4>
                      <div className="flex flex-wrap gap-1.5">
                        {analysis.career_directions.map((c) => (
                          <span
                            key={c}
                            className="bg-indigo-50 text-indigo-700 px-2.5 py-1 rounded-lg text-xs"
                          >
                            {c}
                          </span>
                        ))}
                      </div>
                    </div>

                    <div>
                      <h4 className="text-sm font-medium text-gray-700 mb-2">
                        可發展方向
                      </h4>
                      {analysis.growth_areas.map((g, i) => (
                        <p
                          key={i}
                          className="text-xs text-amber-700 bg-amber-50 rounded-lg px-3 py-2 mb-1"
                        >
                          {g}
                        </p>
                      ))}
                    </div>

                    {analysis.interpersonal_style && (
                      <div>
                        <h4 className="text-sm font-medium text-gray-700 mb-2">
                          人際互動風格
                        </h4>
                        <p className="text-sm text-gray-600 bg-green-50 rounded-lg px-3 py-2">
                          {analysis.interpersonal_style}
                        </p>
                      </div>
                    )}

                    {analysis.challenges && (
                      <div>
                        <h4 className="text-sm font-medium text-gray-700 mb-2">
                          潛在挑戰與建議
                        </h4>
                        <p className="text-sm text-gray-600 bg-orange-50 rounded-lg px-3 py-2">
                          {analysis.challenges}
                        </p>
                      </div>
                    )}

                    {analysis.combination_insight && (
                      <div>
                        <h4 className="text-sm font-medium text-gray-700 mb-2">
                          類型組合洞察
                        </h4>
                        <p className="text-sm text-gray-600 bg-purple-50 rounded-lg px-3 py-2">
                          {analysis.combination_insight}
                        </p>
                      </div>
                    )}

                    {analysis.famous_examples &&
                      analysis.famous_examples.length > 0 && (
                        <div>
                          <h4 className="text-sm font-medium text-gray-700 mb-2">
                            相似特質的知名人物
                          </h4>
                          <div className="flex flex-wrap gap-2">
                            {analysis.famous_examples.map((ex: string) => (
                              <span
                                key={ex}
                                className="bg-gray-100 text-gray-700 px-3 py-1 rounded-lg text-xs"
                              >
                                {ex}
                              </span>
                            ))}
                          </div>
                        </div>
                      )}

                    <div className="text-xs text-gray-400 pt-2 border-t border-gray-100">
                      紀錄時間：
                      {new Date(analysis.created_at).toLocaleString("zh-TW")}
                      ｜理論依據：Holland RIASEC (1997)
                    </div>
                  </div>
                ) : (
                  <div className="text-center text-gray-400 text-sm py-4">
                    載入分析中…
                  </div>
                )}
              </div>
            )}
          </Card>
        );
      })}
    </div>
  );
}
