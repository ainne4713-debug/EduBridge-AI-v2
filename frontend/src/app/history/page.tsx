"use client";
import { studentFetch } from "@/lib/student";
import { useState, useEffect } from "react";
import Link from "next/link";
import "../inner-ui.css";

interface LearningRecord {
  id: number;
  question: string;
  category: string;
  subtype: string | null;
  correct: boolean | null;
  error_type: string | null;
  hint_count: number;
  time_spent: number | null;
  created_at: string;
}

const CAT_LABELS: Record<string, string> = {
  algebra: "代數",
  calculus: "微積分",
  linear_algebra: "線性代數",
  differential_equation: "微分方程",
  geometry: "幾何",
  statistics: "統計",
  arithmetic: "算術",
  unknown: "未知",
};

export default function HistoryPage() {
  const [records, setRecords] = useState<LearningRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);
  const [filter, setFilter] = useState<"all" | "correct" | "wrong">("all");
  const [catFilter, setCatFilter] = useState("");

  const load = () => {
    setLoading(true);
    setError(false);
    studentFetch(
      (process.env.NEXT_PUBLIC_API_URL !== undefined
        ? process.env.NEXT_PUBLIC_API_URL
        : "http://127.0.0.1:8136") + "/api/learning/records",
    )
      .then((r) => {
        if (!r.ok) throw new Error();
        return r.json();
      })
      .then((data) => {
        if (!Array.isArray(data)) throw new Error();
        setRecords(data);
      })
      .catch(() => setError(true))
      .finally(() => setLoading(false));
  };
  useEffect(() => {
    load();
  }, []);

  const filtered = records.filter((r) => {
    if (filter === "correct" && r.correct !== true) return false;
    if (filter === "wrong" && r.correct !== false) return false;
    if (catFilter && r.category !== catFilter) return false;
    return true;
  });

  return (
    <div className="eb-study">
      <h2>回顧練習過的題目</h2>
      <p className="study-intro">查看題目、系統記錄的判定結果與提示次數。</p>
      <div className="study-filter">
        <label className="study-field">
          判定結果
          <select
            value={filter}
            onChange={(e) => setFilter(e.target.value as typeof filter)}
          >
            <option value="all">全部</option>
            <option value="correct">正確</option>
            <option value="wrong">錯誤</option>
          </select>
        </label>
        <label className="study-field">
          題型
          <select
            value={catFilter}
            onChange={(e) => setCatFilter(e.target.value)}
          >
            <option value="">所有題型</option>
            {Object.entries(CAT_LABELS).map(([k, v]) => (
              <option key={k} value={k}>
                {v}
              </option>
            ))}
          </select>
        </label>
      </div>
      {loading ? (
        <p role="status" className="study-count">
          正在載入紀錄…
        </p>
      ) : error ? (
        <div className="study-message" role="alert">
          <h3>無法載入紀錄</h3>
          <p>請確認連線後再試一次。</p>
          <button className="study-button" onClick={load}>
            重新載入
          </button>
        </div>
      ) : filtered.length === 0 ? (
        <div className="study-message">
          <h3>{records.length ? "沒有符合條件的紀錄" : "尚未有學習紀錄"}</h3>
          <p>
            {records.length
              ? "請調整篩選條件。"
              : "開始練習數學題目後，可回到這裡查看紀錄。"}
          </p>
          {!records.length && (
            <Link className="study-link" href="/lab">
              前往函數實驗室
            </Link>
          )}
        </div>
      ) : (
        <>
          <p className="study-count" role="status">
            共 {filtered.length} 筆紀錄
          </p>
          <ul className="study-list">
            {filtered.map((r) => (
              <li key={r.id} className="study-row">
                <div>
                  <div className="study-meta">
                    <span>{CAT_LABELS[r.category] || r.category}</span>
                    {r.subtype && <span>{r.subtype}</span>}
                  </div>
                  <h3>{r.question}</h3>
                  <div className="study-meta">
                    {r.error_type && <span>錯誤類型：{r.error_type}</span>}
                    <span>提示 {r.hint_count} 次</span>
                  </div>
                </div>
                <div className="study-side">
                  <strong
                    className="study-status"
                    data-state={
                      r.correct === false
                        ? "offline"
                        : r.correct === null
                          ? "checking"
                          : "online"
                    }
                  >
                    {r.correct === true
                      ? "記錄為正確"
                      : r.correct === false
                        ? "記錄為錯誤"
                        : "尚未判定"}
                  </strong>
                  <time dateTime={r.created_at}>
                    {new Date(r.created_at).toLocaleString("zh-TW")}
                  </time>
                </div>
              </li>
            ))}
          </ul>
        </>
      )}
      <p className="study-note">
        判定結果依目前系統紀錄呈現，不等同於獨立的學生能力測驗。
      </p>
    </div>
  );
}
