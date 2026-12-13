"use client";
import { studentFetch } from "@/lib/student";
import { useState } from "react";
import { api, SolveResponse } from "@/lib/api";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import Button from "@/components/ui/Button";
import { Skeleton } from "@/components/ui/LoadingSkeleton";
import {
  CheckCircle2,
  AlertTriangle,
  Cpu,
  ArrowRight,
  Sparkles,
} from "lucide-react";

const LEVELS = [
  { value: "elementary", label: "小學" },
  { value: "middle_school", label: "國中" },
  { value: "high_school", label: "高中" },
  { value: "university", label: "大學" },
];
const EXAMPLES = [
  "解方程式 x^2 - 5*x + 6 = 0",
  "微分 x^3 + 2*x",
  "2*x + 4 = 0",
];
const CAT_LABELS: Record<string, string> = {
  arithmetic: "算術",
  algebra: "代數",
  calculus: "微積分",
  linear_algebra: "線性代數",
  differential_equation: "微分方程式",
  statistics: "統計",
  geometry: "幾何",
  unknown: "未知",
};
const FLOW_STEPS = [
  "題目解析",
  "題型分類",
  "選擇 Solver",
  "SymPy 計算",
  "Answer Validator",
  "教學解說",
];

export default function MathPage() {
  const [question, setQuestion] = useState("");
  const [level, setLevel] = useState("high_school");
  const [result, setResult] = useState<SolveResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [flowStep, setFlowStep] = useState(-1);

  const handleSolve = async () => {
    if (loading || !question.trim()) return;
    setLoading(true);
    setError(null);
    setResult(null);
    setFlowStep(0);
    try {
      const API_BASE =
        process.env.NEXT_PUBLIC_API_URL !== undefined
          ? process.env.NEXT_PUBLIC_API_URL
          : "http://127.0.0.1:8136";
      const resp = await studentFetch(`${API_BASE}/api/agent/solve`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question, student_level: level }),
      });
      const res = await resp.json();
      if (!resp.ok)
        throw new Error(
          typeof res.detail === "string" ? res.detail : "請檢查題目格式",
        );
      // Map agent response to existing SolveResponse shape
      const mapped = {
        category: res.category,
        subtype: res.subtype,
        answer: res.answer || [],
        steps: res.steps || [],
        verified: res.verified || false,
        status: res.verified ? "supported" : "unsupported",
        warning: res.warning || res.agent_note,
        recommended_topics: res.recommended_topics || [],
      };
      setResult(mapped as any);
      setFlowStep(5);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "發生錯誤");
      setFlowStep(-1);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="grid grid-cols-1 xl:grid-cols-5 gap-6">
      {/* Left Panel */}
      <div className="xl:col-span-2 space-y-5">
        <Card>
          <h2 className="text-lg font-semibold text-gray-800 mb-4 flex items-center gap-2">
            <Cpu className="w-5 h-5 text-blue-600" /> 小雞解題
          </h2>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            SymPy 多項式與微分 · 不計入答題成績
          </label>
          <textarea
            className="w-full border border-gray-200 rounded-xl p-3 text-gray-800 text-sm focus:outline-none focus:ring-2 focus:ring-blue-300 resize-none"
            rows={4}
            placeholder="例：解方程式 x^2 - 5*x + 6 = 0"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={(e) =>
              e.key === "Enter" &&
              !e.shiftKey &&
              (e.preventDefault(), handleSolve())
            }
          />
          <div className="flex flex-wrap gap-1.5 mt-3">
            {EXAMPLES.map((ex) => (
              <button
                key={ex}
                onClick={() => setQuestion(ex)}
                className="text-xs bg-gray-50 border border-gray-200 hover:bg-blue-50 hover:border-blue-200 text-gray-600 hover:text-blue-700 px-2.5 py-1 rounded-lg transition-colors"
              >
                {ex}
              </button>
            ))}
          </div>
          <div className="flex items-center gap-3 mt-5">
            <select
              value={level}
              onChange={(e) => setLevel(e.target.value)}
              className="border border-gray-200 rounded-xl px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-300"
            >
              {LEVELS.map((l) => (
                <option key={l.value} value={l.value}>
                  {l.label}
                </option>
              ))}
            </select>
            <Button
              onClick={handleSolve}
              disabled={loading || !question.trim()}
              className="ml-auto"
            >
              {loading ? "分析中…" : "送出分析"}
            </Button>
          </div>
        </Card>

        <a className="block text-blue-700" href="/lab">
          到函數實驗室查看圖形與教材 →
        </a>
      </div>
      {/* Right Panel */}
      <div className="xl:col-span-3 space-y-5">
        {error && (
          <Card className="border-red-200 bg-red-50">
            <p className="text-red-700 text-sm">{error}</p>
          </Card>
        )}

        {loading && !result && (
          <Card className="space-y-4">
            <Skeleton className="h-6 w-1/3" />
            <Skeleton className="h-4 w-full" />
            <Skeleton className="h-4 w-2/3" />
            <Skeleton className="h-20 w-full" />
          </Card>
        )}

        {result && (
          <>
            {/* Classification */}
            <Card>
              <h3 className="text-sm font-medium text-gray-700 mb-3">
                題目分類
              </h3>
              <div className="flex flex-wrap gap-2">
                <Badge variant="info">
                  {CAT_LABELS[result.category] || result.category}
                </Badge>
                <Badge variant="purple">{result.subtype}</Badge>
                <Badge variant={result.verified ? "success" : "warning"}>
                  {result.verified ? "✓ 答案已驗證" : "⚠ 未驗證"}
                </Badge>
              </div>
            </Card>

            {/* Answer */}
            <Card>
              <h3 className="text-sm font-medium text-gray-700 mb-3">
                最終答案
              </h3>
              {result.answer.length > 0 ? (
                <div className="flex flex-wrap gap-3">
                  {result.answer.map((a, i) => (
                    <div
                      key={i}
                      className="bg-gradient-to-r from-blue-50 to-blue-50 border border-blue-200 rounded-xl px-5 py-3 font-mono text-lg text-blue-800 font-semibold"
                    >
                      {a}
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-gray-500 text-sm">
                  {result.warning || "無法求解"}
                </p>
              )}
              {result.warning && result.answer.length > 0 && (
                <div className="mt-3 flex items-center gap-2 text-amber-600 text-sm">
                  <AlertTriangle className="w-4 h-4" /> {result.warning}
                </div>
              )}
              {result.verified && result.answer.length > 0 && (
                <div className="mt-3 flex items-center gap-2 text-emerald-600 text-sm">
                  <CheckCircle2 className="w-4 h-4" /> 答案已通過 SymPy 代回驗算
                </div>
              )}
            </Card>

            {/* Steps */}
            {result.steps.length > 0 && (
              <Card>
                <h3 className="text-sm font-medium text-gray-700 mb-3">
                  解題步驟
                </h3>
                <ol className="space-y-3">
                  {result.steps.map((step, i) => (
                    <li key={i} className="flex gap-3 items-start">
                      <span className="flex-shrink-0 w-6 h-6 bg-blue-100 text-blue-700 rounded-full flex items-center justify-center text-xs font-bold">
                        {i + 1}
                      </span>
                      <span className="text-gray-700 text-sm font-mono bg-gray-50 rounded-lg px-3 py-2 flex-1">
                        {step}
                      </span>
                    </li>
                  ))}
                </ol>
              </Card>
            )}

            {/* Recommended */}
            {result.recommended_topics.length > 0 && (
              <Card>
                <h3 className="text-sm font-medium text-gray-700 mb-3 flex items-center gap-2">
                  <Sparkles className="w-4 h-4 text-purple-500" /> 推薦補強主題
                </h3>
                <div className="flex flex-wrap gap-2">
                  {result.recommended_topics.map((t) => (
                    <Badge key={t} variant="purple">
                      {t}
                    </Badge>
                  ))}
                </div>
              </Card>
            )}
          </>
        )}

        {!result && !loading && !error && (
          <Card className="flex flex-col items-center justify-center py-16 text-center">
            <div className="w-20 h-20 bg-blue-50 rounded-full flex items-center justify-center mb-4">
              <Cpu className="w-10 h-10 text-blue-400" />
            </div>
            <h3 className="text-lg font-medium text-gray-700 mb-1">
              輸入題目開始解題
            </h3>
            <p className="text-sm text-gray-400">
              可輸入方程式，或從左側選擇範例
            </p>
          </Card>
        )}
      </div>
    </div>
  );
}
