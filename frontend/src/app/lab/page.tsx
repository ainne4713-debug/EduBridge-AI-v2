"use client";
import { useState, useEffect } from "react";
import { post } from "@/lib/student";
import { api } from "@/lib/api";
import { ChickLogo } from "@/components/ui/ChickLogo";
import { RotateCcw, ArrowUpRight } from "lucide-react";
type Curve = {
  kind: string;
  points: number[][];
  vertex: number[] | null;
  delta: number | null;
  roots: string[];
  verified: boolean;
  real: number[];
};
type ResponseData = {
  mode: string;
  answer: string;
  checks?: string[];
  calculation?: string;
  draft?: string;
  review?: string;
  notice?: string;
  sources: {
    id: string;
    title: string;
    text: string;
    score: number;
    dimensions?: number;
  }[];
};
const fmt = (x: number) => Number(x.toFixed(3));
function Plot({ data }: { data: Curve }) {
  const [h, k] = data.vertex || [0, 0];
  const rx = Math.max(
    6,
    Math.ceil(Math.abs(h) + 2),
    ...data.real.map((x) => Math.ceil(Math.abs(x) + 1)),
  );
  const ry = Math.max(
    6,
    Math.ceil(Math.abs(k) * 1.25),
    Math.ceil(Math.abs(data.points[120][1]) * 1.25),
  );
  const X = (x: number) => 300 + (x * 270) / rx,
    Y = (y: number) => 165 - (y * 140) / ry;
  return (
    <svg
      viewBox="0 0 600 330"
      className="w-full mt-4"
      role="img"
      aria-label={data.kind + "圖形"}
    >
      {Array.from({ length: 11 }, (_, i) => i - 5).map((i) => (
        <g key={i}>
          <path
            d={`M${300 + i * 54} 12V318 M14 ${165 + i * 28}H586`}
            stroke={i ? "#e5ecf6" : "#8192ac"}
            strokeWidth={i ? 1 : 1.6}
          />
          {i % 2 === 0 && (
            <text x={300 + i * 54} y={185} textAnchor="middle">
              {fmt((i * rx) / 5)}
            </text>
          )}
          {i !== 0 && i % 2 === 0 && (
            <text x={292} y={170 - i * 28} textAnchor="end">
              {fmt((i * ry) / 5)}
            </text>
          )}
        </g>
      ))}
      <text x="584" y="155">
        x
      </text>
      <text x="310" y="22">
        y
      </text>
      {data.vertex && (
        <path d={`M${X(h)} 10V320`} stroke="#ba8000" strokeDasharray="6 5" />
      )}
      <polyline
        points={data.points.map(([x, y]) => X(x) + "," + Y(y)).join(" ")}
        fill="none"
        stroke="#1859db"
        strokeWidth="4"
        strokeLinejoin="round"
      />
      {data.real.map((x) => (
        <circle
          key={x}
          cx={X(x)}
          cy={Y(0)}
          r="6"
          fill="#1859db"
          stroke="white"
          strokeWidth={2}
        />
      ))}
      {data.vertex && (
        <circle
          cx={X(h)}
          cy={Y(k)}
          r="7"
          fill="#ffcf3a"
          stroke="#704c00"
          strokeWidth={2}
        />
      )}
    </svg>
  );
}
const initial = [1, -2, -3];
export default function Lab() {
  const [values, set] = useState(initial),
    [a, b, c] = values;
  const [data, show] = useState<Curve>(),
    [error, fail] = useState(false);
  const [question, ask] = useState("判別式怎麼判斷實根的個數？"),
    [level, choose] = useState("入門");
  const [result, reply] = useState<ResponseData>(),
    [busy, wait] = useState(false);
  const [feedback, tell] = useState(""),
    [saving, save] = useState(false);
  const formula =
    [a, b, c]
      .map((n, i) =>
        n
          ? (n < 0 ? "− " : "+ ") +
            (Math.abs(n) === 1 && i !== 2 ? "" : Math.abs(n)) +
            ["x²", "x", ""][i]
          : "",
      )
      .filter(Boolean)
      .join(" ")
      .replace(/^\+ /, "") || "0";
  useEffect(() => {
    const controller = new AbortController();
    show(undefined);
    fail(false);
    reply(undefined);
    tell("");
    const t = setTimeout(
      () =>
        post("curve", { a, b, c }, controller.signal)
          .then(show)
          .catch(() => {
            if (!controller.signal.aborted) fail(true);
          }),
      75,
    );
    return () => {
      clearTimeout(t);
      controller.abort();
    };
  }, [a, b, c]);
  async function check(n: number) {
    if (!data || saving || feedback) return;
    const correct = n === data.real.length;
    save(true);
    try {
      await api.createLearningRecord({
        category: "algebra",
        question: "f(x) = " + formula + " 的相異實根數？你的答案：" + n,
        correct,
        hint_count: 0,
      });
      tell(
        (correct ? "答對了！" : "再試一次，") +
          "Δ = " +
          data.delta +
          "，有 " +
          data.real.length +
          " 個相異實根。調整係數再練習。",
      );
    } catch {
      tell("紀錄儲存失敗，請確認連線。");
    } finally {
      save(false);
    }
  }
  return (
    <div className="studio">
      <div className="flex flex-wrap items-center justify-between gap-3 mb-5">
        <div>
          <div className="eyebrow">數學探索　 /　 01</div>
          <h2>二次函數與圖形</h2>
        </div>
        <button
          className="sub"
          disabled={busy || saving}
          onClick={() => set(initial)}
        >
          <RotateCcw size={16} />
          還原係數
        </button>
      </div>
      <div className="workspace">
        <section className="sheet">
          <div className="flex justify-between items-center flex-wrap gap-2">
            <strong className="equation">f(x) = {formula}</strong>
            <span className="legend">
              ● 實根　<em>●</em> 頂點
            </span>
          </div>
          {data ? (
            <Plot data={data} />
          ) : (
            <div className="aspect-[600/330] grid place-items-center">
              {error ? "無法取得圖形，請確認後端連線。" : "正在計算…"}
            </div>
          )}
          {data && (
            <div className="facts">
              <div>
                頂點
                <b>
                  {data.vertex
                    ? "(" + data.vertex.map(fmt).join(", ") + ")"
                    : "不適用"}
                </b>
              </div>
              <div>
                判別式 Δ<b>{data.delta ?? "不適用"}</b>
              </div>
              <div>
                根 {data.verified && <small>✓ SymPy 代回</small>}
                <b>{data.roots.join(" , ") || (c ? "無解" : "所有數")}</b>
              </div>
            </div>
          )}
        </section>
        <section className="sheet">
          <h3>調整係數</h3>
          <fieldset disabled={busy || saving}>
            {values.map((n, i) => (
              <label key={i} className="slider">
                <span>
                  {["a　開口", "b　一次項", "c　截距"][i]}
                  <b>{n}</b>
                </span>
                <input
                  aria-label={"abc"[i]}
                  type="range"
                  min={i ? -10 : -5}
                  max={i ? 10 : 5}
                  value={n}
                  onChange={(e) =>
                    set(
                      values.map((v, j) =>
                        j === i ? Number(e.target.value) : v,
                      ),
                    )
                  }
                />
              </label>
            ))}
          </fieldset>
          <div className="hint">
            {!a
              ? b
                ? "a 為 0，圖形變成直線。"
                : "a、b 皆為 0，圖形是水平線。"
              : (a > 0
                  ? "開口向上，頂點是最低點。"
                  : "開口向下，頂點是最高點。") +
                "試著改變 c，觀察頂點如何移動。"}
          </div>
        </section>
      </div>
      {!!a && data && (
        <section className="sheet flex items-center flex-wrap gap-4">
          <h3>隨堂練習</h3>
          <span aria-live="polite">
            {feedback || "圖形與 x 軸有幾個交點？"}
          </span>
          {!feedback && (
            <div className="flex gap-2 sm:ml-auto">
              {[0, 1, 2].map((n) => (
                <button
                  className="sub"
                  disabled={saving}
                  key={n}
                  onClick={() => check(n)}
                >
                  {n} 個
                </button>
              ))}
            </div>
          )}
        </section>
      )}
      <section className="sheet">
        <div className="flex gap-3 items-center">
          <ChickLogo className="w-10 h-10" />
          <h3>問問小雞</h3>
          <select
            aria-label="解說程度"
            disabled={busy}
            className="ml-auto"
            value={level}
            onChange={(e) => {
              choose(e.target.value);
              reply(undefined);
            }}
          >
            <option>入門</option>
            <option>進階</option>
          </select>
        </div>
        <form
          className="flex flex-wrap gap-3 my-4"
          onSubmit={async (e) => {
            e.preventDefault();
            wait(true);
            reply(undefined);
            try {
              reply(await post("ask", { question, level, a, b, c }));
            } catch {
              reply({ mode: "連線失敗", answer: "請稍後再試。", sources: [] });
            } finally {
              wait(false);
            }
          }}
        >
          <input
            aria-label="教材問題"
            className="flex-1 min-w-0"
            minLength={2}
            maxLength={250}
            required
            disabled={busy}
            value={question}
            onChange={(e) => {
              ask(e.target.value);
              reply(undefined);
            }}
          />
          <button
            className="go"
            disabled={busy || !data || question.trim().length < 2}
          >
            {busy ? "處理中…" : "查詢教材"}
            <ArrowUpRight size={17} />
          </button>
        </form>
        <p className="text-sm text-slate-500">
          依目前函數檢索自編講義。啟用模型時，問題會送至設定的模型服務，請勿輸入個資。
        </p>
        {result && (
          <article aria-live="polite">
            {result.calculation && (
              <p className="hint mt-4">SymPy 計算　{result.calculation}</p>
            )}
            <h4>{result.mode}</h4>
            <p>{result.answer}</p>
            <small>{result.notice}</small>
            {result.draft && (
              <details>
                <summary>查看初稿與自我檢查</summary>
                <p>{result.draft}</p>
                <h4>程式檢查</h4>
                <p>{result.checks?.join("、")}</p>
                <h4>模型檢查意見</h4>
                <p>{result.review}</p>
              </details>
            )}
            {result.sources.map((s) => (
              <details key={s.id}>
                <summary>
                  [{s.id}] {s.title}　·　
                  {s.dimensions
                    ? s.dimensions + " 維向量混合分數"
                    : "TF-IDF 相似度"}{" "}
                  {s.score}
                </summary>
                <p>{s.text}</p>
              </details>
            ))}
          </article>
        )}
      </section>
    </div>
  );
}
