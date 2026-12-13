"use client";
import { useState, useEffect } from "react";
import { api, LearningProfile } from "@/lib/api";
import Link from "next/link";
import { AbilityChart } from "@/components/dashboard/AbilityChart";
import "../inner-ui.css";

const CAT_LABELS: Record<string, string> = {
  algebra: "代數",
  calculus: "微積分",
  linear_algebra: "線性代數",
  differential_equation: "微分方程",
  engineering_mathematics: "工程數學",
  geometry: "幾何",
  statistics: "統計",
};

const SUGGESTIONS: Record<string, string[]> = {
  algebra: ["複習因式分解", "完成一元二次方程式練習"],
  calculus: ["建立微積分基礎", "練習導函數計算"],
  linear_algebra: ["挑戰線性代數矩陣題", "學習行列式運算"],
  differential_equation: ["理解分離變數法", "一階 ODE 練習"],
  geometry: ["複習三角函數", "面積計算練習"],
  statistics: ["學習基本機率", "平均數與標準差"],
};

export default function ProfilePage() {
  const [profile, setProfile] = useState<LearningProfile | null>(null);
  const [loading, setLoading] = useState(true);

  const [error, setError] = useState(false);
  const load = () => {
    setLoading(true);
    setError(false);
    api
      .getProfile()
      .then(setProfile)
      .catch(() => setError(true))
      .finally(() => setLoading(false));
  };
  useEffect(() => {
    load();
  }, []);

  if (loading)
    return (
      <div className="eb-study">
        <p role="status">正在載入學習能力…</p>
      </div>
    );
  if (error)
    return (
      <div className="eb-study">
        <div className="study-message" role="alert">
          <h3>無法載入學習能力</h3>
          <p>請確認連線後再試一次。</p>
          <button className="study-button" onClick={load}>
            重新載入
          </button>
        </div>
      </div>
    );

  const scores = Object.fromEntries(
    Object.entries(profile?.scores || {}).filter(
      ([key]) =>
        !profile?.categories?.[key] ||
        profile.categories[key].status === "ready",
    ),
  );
  const total = profile?.total_questions || 0;
  const correct = profile?.correct_count || 0;
  const rate = total > 0 ? Math.round((correct / total) * 100) : 0;
  const avg =
    Object.values(scores).length > 0
      ? Math.round(
          Object.values(scores).reduce((a, b) => a + b, 0) /
            Object.values(scores).length,
        )
      : 0;

  const sorted = Object.entries(scores).sort((a, b) => b[1] - a[1]);
  const strengths = sorted.filter(([, v]) => v >= 70);
  const weaknesses = sorted.filter(([, v]) => v < 50);

  return (
    <div className="eb-study">
      <h2>了解目前的學習進度</h2>
      <p className="study-intro">
        依據現有練習紀錄整理。尚未累積足夠資料的題型不顯示能力分數。
      </p>
      <dl className="study-summary">
        {[
          ["平均能力分數", sorted.length ? `${avg}%` : "—"],
          ["記錄題數", total],
          ["系統紀錄正確率", total ? `${rate}%` : "—"],
          ["已有分數的題型", sorted.length],
        ].map(([label, value]) => (
          <div key={label}>
            <dt>{label}</dt>
            <dd>{value}</dd>
          </div>
        ))}
      </dl>
      <div className="study-columns">
        <section className="study-section">
          <h3>各題型能力</h3>
          {Object.entries(CAT_LABELS).map(([key, label]) => {
            const detail = profile?.categories?.[key];
            const score =
              detail && detail.status !== "ready" ? undefined : scores[key];
            return (
              <div className="study-score" key={key}>
                <span>{label}</span>
                <div className="study-track" aria-hidden="true">
                  {score !== undefined && (
                    <span
                      style={{ width: `${Math.min(100, Math.max(0, score))}%` }}
                    />
                  )}
                </div>
                <small>
                  {score !== undefined
                    ? `${score}%`
                    : detail?.status === "insufficient"
                      ? "資料不足"
                      : "尚無資料"}
                </small>
              </div>
            );
          })}
        </section>
        <section className="study-section">
          <h3>能力雷達圖</h3>
          <AbilityChart scores={scores} categories={profile?.categories} />
        </section>
      </div>
      <div className="study-columns">
        <section className="study-section">
          <h3>目前的優勢題型</h3>
          <p>
            {strengths.length
              ? strengths.map(([k]) => CAT_LABELS[k] || k).join("、")
              : "目前沒有足夠資料辨識優勢。"}
          </p>
        </section>
        <section className="study-section">
          <h3>可以加強的題型</h3>
          <p>
            {weaknesses.length
              ? weaknesses.map(([k]) => CAT_LABELS[k] || k).join("、")
              : "目前未有符合加強條件的題型。"}
          </p>
        </section>
      </div>
      <section className="study-section">
        <h3>下一步學習建議</h3>
        {sorted.length ? (
          <ul className="study-list">
            {(weaknesses.length > 0 ? weaknesses : sorted)
              .slice(0, 4)
              .flatMap(([k]) =>
                (SUGGESTIONS[k] || []).map((s) => (
                  <li key={`${k}-${s}`} className="study-row">
                    <span>{s}</span>
                    <span className="study-meta">{CAT_LABELS[k] || k}</span>
                  </li>
                )),
              )}
          </ul>
        ) : (
          <p className="study-description">
            完成練習並累積資料後，這裡會顯示建議。
          </p>
        )}
        <p className="study-note">
          <Link className="study-link" href="/lab">
            前往函數實驗室
          </Link>
          　
          <Link className="study-link" href="/history">
            查看學習紀錄
          </Link>
        </p>
      </section>
      <p className="study-note">
        此頁顯示原系統提供的統計，不是獨立的能力診斷結果。
      </p>
    </div>
  );
}
