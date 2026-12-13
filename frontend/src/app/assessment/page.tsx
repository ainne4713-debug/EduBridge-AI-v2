"use client";
import { studentFetch } from "@/lib/student";
import { useState } from "react";
import { DIMENSIONS, QUESTIONS, type DimensionKey } from "@/lib/riasec";
import { Card } from "@/components/ui/Card";
import Button from "@/components/ui/Button";

import { Info } from "lucide-react";
import { AssessmentHistory } from "@/components/dashboard/AssessmentHistory";

/**
 * 基於 Holland RIASEC 理論的性向測驗
 * 六大類型：實用型(R)、研究型(I)、藝術型(A)、社會型(S)、企業型(E)、事務型(C)
 * 每個類型 5 題，共 30 題
 * 參考：Holland, J.L. (1997). Making Vocational Choices (3rd ed.)
 */

// RIASEC 六大類型定義
// 根據 RIASEC 結果推薦學科方向
const CAREER_MAP: Record<string, { fields: string[]; description: string }> = {
  RI: {
    fields: ["工程學", "資訊科技", "機械設計"],
    description: "適合需要邏輯思考與動手實作的領域",
  },
  IR: {
    fields: ["資料科學", "物理學", "生物技術"],
    description: "適合需要研究分析與技術應用的領域",
  },
  IA: {
    fields: ["建築設計", "UX 設計", "科學插畫"],
    description: "適合結合分析能力與創意表達的領域",
  },
  IS: {
    fields: ["醫學", "心理學", "教育研究"],
    description: "適合將研究應用於幫助他人的領域",
  },
  IE: {
    fields: ["創業", "管理顧問", "技術主管"],
    description: "適合將專業知識轉化為商業價值的領域",
  },
  IC: {
    fields: ["會計學", "精算", "品質管理"],
    description: "適合需要精確分析與系統化處理的領域",
  },
  AI: {
    fields: ["科技藝術", "遊戲設計", "動畫製作"],
    description: "適合結合創意與技術的跨領域工作",
  },
  SE: {
    fields: ["教育管理", "人力資源", "公共關係"],
    description: "適合需要人際互動與組織領導的領域",
  },
  EC: {
    fields: ["金融管理", "企業管理", "行銷策略"],
    description: "適合需要決策力與組織能力的領域",
  },
  RE: {
    fields: ["營建管理", "製造業管理", "運動科學"],
    description: "適合結合實務技能與領導能力的領域",
  },
};

type Phase = "intro" | "quiz" | "result";

export default function AssessmentPage() {
  const [phase, setPhase] = useState<Phase>("intro");
  const [currentQ, setCurrentQ] = useState(0);
  const [answers, setAnswers] = useState<number[]>([]);
  const [scores, setScores] = useState<Record<string, number>>({});
  const [analysis, setAnalysis] = useState<any>(null);

  const handleAnswer = (val: number) => {
    const next = [...answers];
    next[currentQ] = val;
    setAnswers(next);

    if (currentQ < QUESTIONS.length - 1) {
      setCurrentQ(currentQ + 1);
    } else {
      // Calculate scores
      const dimScores: Record<DimensionKey, number> = {
        R: 0,
        I: 0,
        A: 0,
        S: 0,
        E: 0,
        C: 0,
      };
      QUESTIONS.forEach((q, i) => {
        dimScores[q.dimension] += next[i] || 0;
      });
      // Normalize to 0-100
      const maxPossible = 5 * 5; // 5 questions × max 5 points
      const normalized: Record<string, number> = {};
      Object.entries(dimScores).forEach(([k, v]) => {
        normalized[DIMENSIONS[k as DimensionKey].name] = Math.round(
          (v / maxPossible) * 100,
        );
      });
      setScores(normalized);
      localStorage.setItem("riasec_scores", JSON.stringify(dimScores));
      localStorage.setItem("riasec_normalized", JSON.stringify(normalized));
      // Save to backend
      const sorted = Object.entries(dimScores).sort((a, b) => b[1] - a[1]);
      const code = sorted[0][0] + sorted[1][0];
      studentFetch(
        (process.env.NEXT_PUBLIC_API_URL !== undefined
          ? process.env.NEXT_PUBLIC_API_URL
          : "http://127.0.0.1:8136") + "/api/assessment/submit",
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            answers: next,
            scores: dimScores,
            holland_code: code,
          }),
        },
      )
        .then(async (r) => {
          if (!r.ok) throw Error();
          const { id } = await r.json();
          const response = await studentFetch(
            (process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8136") +
              "/api/assessment/" +
              id +
              "/analysis",
          );
          if (response.ok) setAnalysis(await response.json());
        })
        .catch(() => alert("本機已完成測驗，後端未能同步。"));
      setPhase("result");
    }
  };

  const goBack = () => {
    if (currentQ > 0) setCurrentQ(currentQ - 1);
  };

  // Get top 2 types for career recommendations
  const getTopTypes = (): string => {
    const raw = JSON.parse(localStorage.getItem("riasec_scores") || "{}");
    const sorted = Object.entries(raw).sort(
      (a, b) => (b[1] as number) - (a[1] as number),
    );
    if (sorted.length >= 2) return sorted[0][0] + sorted[1][0];
    return "IR";
  };

  // ── Intro ──
  if (phase === "intro") {
    return (
      <div className="max-w-2xl mx-auto space-y-6">
        <section className="eb-assessment-intro">
          <h2>RIASEC 性向測驗</h2>
          <p>
            基於 Holland
            職業興趣理論。請依照你實際的興趣回答，不需要猜測哪個答案比較好。
          </p>
          <p className="eb-quiet">共 30 題，預估 5–8 分鐘。</p>
          <Button onClick={() => setPhase("quiz")} size="lg">
            開始測驗
          </Button>
        </section>

        <Card>
          <div className="flex items-start gap-3">
            <Info className="w-5 h-5 text-blue-500 flex-shrink-0 mt-0.5" />
            <div>
              <h3 className="text-sm font-semibold text-gray-700 mb-2">
                關於此測驗
              </h3>
              <p className="text-sm text-gray-600 mb-2">
                本測驗採用 John Holland 教授提出的 RIASEC
                職業興趣理論，將人格特質分為六大類型：
                實用型(R)、研究型(I)、藝術型(A)、社會型(S)、企業型(E)、事務型(C)。
              </p>
              <p className="text-sm text-gray-600 mb-2">
                透過了解你的興趣傾向，系統可以推薦適合的學習方向與教育資源。
              </p>
              <p className="text-xs text-gray-400">
                參考文獻：Holland, J.L. (1997). Making Vocational Choices: A
                Theory of Vocational Personalities and Work Environments (3rd
                ed.). Psychological Assessment Resources.
              </p>
            </div>
          </div>
        </Card>

        <Card>
          <h3 className="text-sm font-semibold text-gray-700 mb-3">
            六大類型簡介
          </h3>
          <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
            {Object.entries(DIMENSIONS).map(([key, dim]) => (
              <div
                key={key}
                className="p-3 rounded-xl bg-gray-50 border border-gray-100"
              >
                <div className="flex items-center gap-2 mb-1">
                  <span
                    className="w-3 h-3 rounded-full"
                    style={{ backgroundColor: dim.color }}
                  />
                  <span className="text-sm font-medium text-gray-800">
                    {dim.name}
                  </span>
                </div>
                <p className="text-xs text-gray-500">{dim.description}</p>
              </div>
            ))}
          </div>
        </Card>

        <AssessmentHistory />
      </div>
    );
  }

  // ── Quiz ──
  if (phase === "quiz") {
    const q = QUESTIONS[currentQ];
    const progress = ((currentQ + 1) / QUESTIONS.length) * 100;
    return (
      <div className="max-w-2xl mx-auto">
        <section className="eb-exercise" aria-label="正式 RIASEC 測驗">
          <div className="eb-exercise-head">
            <span>RIASEC 性向測驗</span>
            <span>
              第 {currentQ + 1} / {QUESTIONS.length} 題
            </span>
          </div>
          <div
            className="eb-progress"
            role="progressbar"
            aria-label="測驗進度"
            aria-valuemin={0}
            aria-valuemax={QUESTIONS.length}
            aria-valuenow={currentQ + 1}
          >
            <span style={{ width: `${progress}%` }} />
          </div>
          <h2 className="eb-question" aria-live="polite">
            {q.text}
          </h2>
          <div className="eb-scale" role="group" aria-label="符合程度">
            {[1, 2, 3, 4, 5].map((v) => (
              <button
                key={v}
                aria-label={`${v} ${["完全不符合", "不太符合", "普通", "符合", "非常符合"][v - 1]}`}
                aria-pressed={answers[currentQ] === v}
                onClick={() =>
                  setAnswers((old) => {
                    const next = [...old];
                    next[currentQ] = v;
                    return next;
                  })
                }
              >
                {v}
              </button>
            ))}
          </div>
          <div className="eb-ends">
            <span>完全不符合</span>
            <span>非常符合</span>
          </div>
          <div className="eb-exercise-foot">
            <button
              className="eb-back"
              onClick={goBack}
              disabled={currentQ === 0}
            >
              上一題
            </button>
            <button
              className="eb-next"
              disabled={answers[currentQ] === undefined}
              onClick={() => handleAnswer(answers[currentQ])}
            >
              {currentQ === QUESTIONS.length - 1 ? "查看結果" : "下一題"}
            </button>
          </div>
        </section>
      </div>
    );
  }

  // ── Result ──
  const topCode = getTopTypes();
  const recommendation = CAREER_MAP[topCode] || {
    fields: topCode.split("").map((k) => DIMENSIONS[k as DimensionKey].name),
    description: "可從以下兩種興趣的交集探索活動。",
  };
  const rawScores = JSON.parse(localStorage.getItem("riasec_scores") || "{}");
  const sortedDims = Object.entries(rawScores).sort(
    (a, b) => (b[1] as number) - (a[1] as number),
  );
  const top3 = sortedDims.slice(0, 3);

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      {/* Radar Chart */}
      <Card>
        <h2 className="text-xl font-bold text-gray-800 mb-2 text-center">
          RIASEC 測驗結果
        </h2>
        <p className="text-sm text-gray-500 text-center mb-4">
          你的 Holland Code:{" "}
          <span className="font-bold text-indigo-600">{topCode}</span>
        </p>
        <div className="space-y-3">
          {Object.entries(scores).map(([name, value]) => (
            <div key={name} className="flex gap-3 items-center">
              <span>{name}</span>
              <progress
                max={100}
                value={value}
                className="flex-1 min-w-0 accent-blue-700"
              />
              <b>{value}%</b>
            </div>
          ))}
        </div>
        <p className="text-sm mt-3">
          各類型分數為自評得分佔滿分的比例。同分時依題組順序排列，結果供探索興趣參考。
        </p>
      </Card>

      {/* Top 3 Types */}
      <Card>
        <h3 className="text-lg font-semibold text-gray-800 mb-4">
          你的主要類型
        </h3>
        <div className="space-y-3">
          {top3.map(([key, value], i) => {
            const dim = DIMENSIONS[key as DimensionKey];
            const pct = Math.round(((value as number) / 25) * 100);
            return (
              <div
                key={key}
                className="flex items-center gap-4 p-3 rounded-xl bg-gray-50"
              >
                <span className="text-2xl font-bold text-gray-300">
                  #{i + 1}
                </span>
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-1">
                    <span
                      className="w-3 h-3 rounded-full"
                      style={{ backgroundColor: dim.color }}
                    />
                    <span className="font-medium text-gray-800">
                      {dim.name}（{dim.en}）
                    </span>
                    <span className="text-sm text-gray-500">{pct}%</span>
                  </div>
                  <p className="text-xs text-gray-500">{dim.description}</p>
                </div>
              </div>
            );
          })}
        </div>
      </Card>

      {/* Career Recommendation */}
      <Card>
        <h3 className="text-lg font-semibold text-gray-800 mb-3">
          推薦學習方向
        </h3>
        <p className="text-sm text-gray-600 mb-4">
          {recommendation.description}
        </p>
        <div className="flex flex-wrap gap-2">
          {recommendation.fields.map((field) => (
            <span
              key={field}
              className="bg-[#edf2fc] border border-indigo-200 px-4 py-2 rounded-xl text-sm font-medium text-indigo-700"
            >
              {field}
            </span>
          ))}
        </div>
      </Card>

      {/* Detailed Analysis from Backend */}
      {analysis && (
        <>
          <Card>
            <h3 className="text-lg font-semibold text-gray-800 mb-4">
              學習風格分析
            </h3>
            <p className="text-sm text-gray-700 bg-blue-50 rounded-xl p-4 mb-4">
              {analysis.learning_style}
            </p>
            <h4 className="text-sm font-medium text-gray-700 mb-2">學習建議</h4>
            <ul className="space-y-2">
              {analysis.study_recommendations?.map((rec: string, i: number) => (
                <li
                  key={i}
                  className="flex items-start gap-2 text-sm text-gray-600"
                >
                  <span className="w-5 h-5 bg-indigo-100 text-indigo-700 rounded-full flex items-center justify-center text-xs flex-shrink-0">
                    {i + 1}
                  </span>
                  {rec}
                </li>
              ))}
            </ul>
          </Card>

          <Card>
            <h3 className="text-lg font-semibold text-gray-800 mb-4">
              個人特質與優勢
            </h3>
            <div className="flex flex-wrap gap-2 mb-4">
              {analysis.strengths?.map((s: string) => (
                <span
                  key={s}
                  className="bg-emerald-50 border border-emerald-200 text-emerald-700 px-3 py-1.5 rounded-lg text-sm"
                >
                  {s}
                </span>
              ))}
            </div>
            <h4 className="text-sm font-medium text-gray-700 mb-2">
              可發展方向
            </h4>
            <div className="space-y-2">
              {analysis.growth_areas?.map((g: string, i: number) => (
                <p
                  key={i}
                  className="text-sm text-gray-600 bg-amber-50 rounded-lg px-3 py-2"
                >
                  {g}
                </p>
              ))}
            </div>
          </Card>

          <Card>
            <h3 className="text-lg font-semibold text-gray-800 mb-3">
              適合的職業與學科方向
            </h3>
            <div className="flex flex-wrap gap-2">
              {analysis.career_directions?.map((c: string) => (
                <span
                  key={c}
                  className="bg-[#edf2fc] border border-indigo-200 px-4 py-2 rounded-xl text-sm font-medium text-indigo-700"
                >
                  {c}
                </span>
              ))}
            </div>
          </Card>

          {analysis.total_assessments > 1 && (
            <Card className="bg-blue-50">
              <p className="text-sm text-blue-700">
                你已完成 {analysis.total_assessments}{" "}
                次性向測驗，系統會追蹤你的興趣變化趨勢。
              </p>
            </Card>
          )}
        </>
      )}

      {/* Theory explanation */}
      <Card className="bg-gray-50">
        <div className="flex items-start gap-3">
          <Info className="w-5 h-5 text-gray-400 flex-shrink-0 mt-0.5" />
          <div>
            <p className="text-xs text-gray-500">
              本結果基於 Holland RIASEC
              理論，僅供參考。建議搭配專業輔導老師的意見，
              進一步了解自己的興趣與能力。性向會隨著經驗和學習而改變，定期重新評估有助於規劃學習方向。
            </p>
          </div>
        </div>
      </Card>

      {/* Actions */}
      <div className="flex justify-center gap-3">
        <Button
          onClick={() => {
            setPhase("intro");
            setCurrentQ(0);
            setAnswers([]);
          }}
          variant="secondary"
        >
          重新測驗
        </Button>
        <Button onClick={() => (window.location.href = "/resources")}>
          瀏覽推薦資源
        </Button>
      </div>

      <AssessmentHistory />
    </div>
  );
}
