"use client";
import { useState, useEffect } from "react";
import { api, Resource } from "@/lib/api";
import "../inner-ui.css";

const DIFFICULTY_MAP: Record<string, { label: string; variant: string }> = {
  beginner: { label: "入門", variant: "success" },
  intermediate: { label: "中級", variant: "warning" },
  advanced: { label: "進階", variant: "error" },
};
const TYPE_LABELS: Record<string, string> = {
  video: "影片",
  article: "文章",
  exercise: "練習",
  course: "課程",
};

const SUBJECT_FILTERS = [
  { value: "", label: "全部科目" },
  { value: "mathematics", label: "數學" },
  { value: "english", label: "英文" },
  { value: "physics", label: "物理" },
  { value: "chemistry", label: "化學" },
  { value: "biology", label: "生物" },
  { value: "computer_science", label: "資訊" },
  { value: "earth_science", label: "地科" },
  { value: "engineering", label: "工程" },
];

const TOPIC_LABELS: Record<string, string> = {
  arithmetic: "算術",
  algebra: "代數",
  calculus: "微積分",
  geometry: "幾何",
  statistics: "統計",
  linear_algebra: "線性代數",
  engineering_mathematics: "工程數學",
  listening: "聽力",
  speaking: "口說",
  reading: "閱讀",
  writing: "寫作",
  english: "英文",
  physics: "物理",
  chemistry: "化學",
  biology: "生物",
  programming: "程式設計",
  ai: "人工智慧",
  natural_science: "自然科學",
  earth_science: "地球科學",
  study_skills: "學習方法",
};

export default function ResourcesPage() {
  const [resources, setResources] = useState<Resource[]>([]);
  const [keyword, setKeyword] = useState("");
  const [difficulty, setDifficulty] = useState("");
  const [subject, setSubject] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      const data =
        keyword || difficulty || subject
          ? await api.searchResources({
              keyword: keyword || undefined,
              difficulty: difficulty || undefined,
              subject: subject || undefined,
            })
          : await api.getResources();
      if (!Array.isArray(data)) throw new Error("Invalid resource list");
      setResources(data);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "載入失敗");
    } finally {
      setLoading(false);
    }
  };

  // eslint-disable-next-line react-hooks/exhaustive-deps
  useEffect(() => {
    load();
  }, []);

  return (
    <div className="eb-study">
      <h2>找適合你的教材</h2>
      <p className="study-intro">
        依照科目、難度或關鍵字搜尋，直接前往原始教材網站。
      </p>
      <form
        className="study-filter"
        onSubmit={(e) => {
          e.preventDefault();
          void load();
        }}
      >
        <label className="study-field study-grow">
          關鍵字
          <input
            type="search"
            placeholder="例如：二次函數"
            value={keyword}
            onChange={(e) => setKeyword(e.target.value)}
          />
        </label>
        <label className="study-field">
          科目
          <select value={subject} onChange={(e) => setSubject(e.target.value)}>
            {SUBJECT_FILTERS.map((s) => (
              <option key={s.value} value={s.value}>
                {s.label}
              </option>
            ))}
          </select>
        </label>
        <label className="study-field">
          難度
          <select
            value={difficulty}
            onChange={(e) => setDifficulty(e.target.value)}
          >
            <option value="">全部</option>
            <option value="beginner">入門</option>
            <option value="intermediate">中級</option>
            <option value="advanced">進階</option>
          </select>
        </label>
        <button className="study-button" disabled={loading}>
          搜尋教材
        </button>
      </form>
      {loading ? (
        <p role="status" className="study-count">
          正在載入教材…
        </p>
      ) : error ? (
        <div role="alert" className="study-message">
          <h3>無法載入教材</h3>
          <p>請確認網路或後端服務是否正常，再重新搜尋。</p>
          <button className="study-button" onClick={load}>
            重新載入
          </button>
        </div>
      ) : resources.length === 0 ? (
        <div className="study-message">
          <h3>沒有符合條件的教材</h3>
          <p>試著更換關鍵字，或選擇全部科目與難度。</p>
        </div>
      ) : (
        <>
          <p className="study-count" role="status">
            共 {resources.length} 筆教材
          </p>
          <ul className="study-list">
            {resources.map((r) => (
              <li key={r.id} className="study-row">
                <div>
                  <div className="study-meta">
                    <span>{TYPE_LABELS[r.content_type] || r.content_type}</span>
                    <span>{TOPIC_LABELS[r.topic] || r.topic}</span>
                    <span>
                      {DIFFICULTY_MAP[r.difficulty]?.label || r.difficulty}
                    </span>
                  </div>
                  <h3>
                    <a
                      href={r.source_url}
                      target="_blank"
                      rel="noopener noreferrer"
                    >
                      {r.title}
                    </a>
                  </h3>
                  {r.description && (
                    <p className="study-description">{r.description}</p>
                  )}
                  {r.prerequisites && (
                    <p className="study-note">先備知識：{r.prerequisites}</p>
                  )}
                </div>
                <div className="study-side">
                  <strong>{r.source_name}</strong>
                  {!!r.duration_minutes && (
                    <span>{r.duration_minutes} 分鐘</span>
                  )}
                  <a
                    className="study-link"
                    href={r.source_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    aria-label={`開啟教材：${r.title}（新分頁）`}
                  >
                    開啟教材
                  </a>
                </div>
              </li>
            ))}
          </ul>
        </>
      )}
    </div>
  );
}
