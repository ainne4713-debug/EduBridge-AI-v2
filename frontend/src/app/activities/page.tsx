"use client";
import { studentFetch } from "@/lib/student";
import { useState, useEffect } from "react";
import "../inner-ui.css";

const API_BASE =
  process.env.NEXT_PUBLIC_API_URL !== undefined
    ? process.env.NEXT_PUBLIC_API_URL
    : "http://127.0.0.1:8136";

interface Activity {
  id: number;
  title: string;
  description: string | null;
  category: string;
  source_name: string;
  source_url: string;
  link_status: string | null;
  deadline: string | null;
  target_audience: string | null;
  organizer: string | null;
  created_at: string;
}

const CATEGORIES = [
  { value: "", label: "全部" },
  { value: "scholarship", label: "獎學金" },
  { value: "opportunity", label: "機會" },
  { value: "competition", label: "競賽" },
];
const CAT_LABELS: Record<string, string> = {
  scholarship: "獎學金",
  opportunity: "機會",
  competition: "競賽",
};

export default function ActivitiesPage() {
  const [activities, setActivities] = useState<Activity[]>([]);
  const [filter, setFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [keyword, setKeyword] = useState("");
  const [error, setError] = useState(false);

  const load = (category: string, search?: string) => {
    setLoading(true);
    setError(false);
    const params = new URLSearchParams();
    if (category) params.set("category", category);
    if (search) params.set("keyword", search);
    params.set("limit", "100");
    const url = `${API_BASE}/api/activities?${params}`;
    studentFetch(url)
      .then((r) => {
        if (!r.ok) throw new Error();
        return r.json();
      })
      .then((data) => {
        if (!Array.isArray(data)) throw new Error();
        setActivities(data);
      })
      .catch(() => setError(true))
      .finally(() => setLoading(false));
  };

  // eslint-disable-next-line react-hooks/exhaustive-deps
  useEffect(() => {
    load(filter, keyword);
  }, [filter]);

  // Filter out expired activities
  const now = new Date();
  const activeActivities = activities.filter((a) => {
    if (!a.deadline) return true; // no deadline = always show
    // Try to parse deadline like "2026 年 8 月 15 日" or "隨時申請"
    if (a.deadline.includes("隨時")) return true;
    const match = a.deadline.match(
      /(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})?\s*日?/,
    );
    if (!match) return true; // can't parse = show it
    const year = parseInt(match[1]);
    const month = parseInt(match[2]) - 1;
    const day = match[3] ? parseInt(match[3]) : 28;
    const deadlineDate = new Date(year, month, day, 23, 59, 59);
    return deadlineDate >= now;
  });

  return (
    <div className="eb-study">
      <h2>找下一個學習機會</h2>
      <p className="study-intro">
        這裡展示原版內建的活動範例。報名條件與日期請以主辦單位公告為準。
      </p>
      <form
        className="study-filter"
        onSubmit={(e) => {
          e.preventDefault();
          load(filter, keyword);
        }}
      >
        <label className="study-field study-grow">
          搜尋活動
          <input
            type="search"
            placeholder="活動名稱、主辦單位或對象"
            value={keyword}
            onChange={(e) => setKeyword(e.target.value)}
          />
        </label>
        <button className="study-button" disabled={loading}>
          搜尋活動
        </button>
      </form>
      <div className="study-tabs" role="group" aria-label="活動類別">
        {CATEGORIES.map((cat) => (
          <button
            key={cat.value}
            aria-pressed={filter === cat.value}
            disabled={loading}
            onClick={() => setFilter(cat.value)}
          >
            {cat.label}
          </button>
        ))}
      </div>
      {loading ? (
        <p className="study-count" role="status">
          正在載入活動…
        </p>
      ) : error ? (
        <div className="study-message" role="alert">
          <h3>無法載入活動</h3>
          <p>請確認連線後再試一次。</p>
          <button
            className="study-button"
            onClick={() => load(filter, keyword)}
          >
            重新載入
          </button>
        </div>
      ) : activeActivities.length === 0 ? (
        <div className="study-message">
          <h3>目前沒有符合條件的活動</h3>
          <p>可切換活動類別或更換搜尋關鍵字。</p>
        </div>
      ) : (
        <>
          <p className="study-count" role="status">
            共 {activeActivities.length} 筆活動
          </p>
          <ul className="study-list">
            {activeActivities.map((a) => (
              <li key={a.id} className="study-row">
                <div>
                  <div className="study-meta">
                    <span>{CAT_LABELS[a.category] || a.category}</span>
                    <span>{a.target_audience || "對象未指定"}</span>
                  </div>
                  <h3>
                    {a.link_status === "broken" ? (
                      a.title
                    ) : (
                      <a
                        href={a.source_url}
                        target="_blank"
                        rel="noopener noreferrer"
                      >
                        {a.title}
                      </a>
                    )}
                  </h3>
                  {a.description && (
                    <p className="study-description">{a.description}</p>
                  )}
                  <p className="study-meta">
                    {a.organizer ? `主辦：${a.organizer}` : a.source_name}
                  </p>
                </div>
                <div className="study-side">
                  <span>報名截止</span>
                  <strong>{a.deadline || "未提供日期"}</strong>
                  {a.link_status === "broken" ? (
                    <span className="study-status" data-state="offline">
                      連結已失效
                    </span>
                  ) : (
                    <a
                      className="study-link"
                      href={a.source_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      aria-label={`查看活動：${a.title}（新分頁）`}
                    >
                      查看活動
                    </a>
                  )}
                </div>
              </li>
            ))}
          </ul>
        </>
      )}
    </div>
  );
}
