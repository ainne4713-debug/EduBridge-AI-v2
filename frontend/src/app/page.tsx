"use client";
import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { QUESTIONS } from "@/lib/riasec";
import { api, type Recommendation } from "@/lib/api";

const PREVIEW = [QUESTIONS[0], QUESTIONS[5], QUESTIONS[10]];
const TYPES = [
  ["R", "實用型"],
  ["I", "研究型"],
  ["A", "藝術型"],
  ["S", "社會型"],
  ["E", "企業型"],
  ["C", "事務型"],
];
const SCALE = ["非常不同意", "不同意", "普通", "同意", "非常同意"];
const TASKS = [
  {
    href: "/lab",
    title: "函數實驗室",
    description: "調整拋物線，練習判別式，再向小雞查詢教材。",
    path: "M5 4v23h23M8 8q8 32 19 0",
  },
  {
    href: "/resources",
    title: "教育資源",
    description: "依科目、主題與難度尋找教材。",
    path: "M16 8c-4-4-8-4-13-3v20c5-1 9-1 13 3 4-4 8-4 13-3V5c-5-1-9-1-13 3Zm0 0v20",
  },
  {
    href: "/activities",
    title: "活動資訊",
    description: "探索競賽、工作坊與其他學習機會。",
    path: "M5 7h22v21H5zM10 3v8m12-8v8M5 14h22m-16 5h3m4 0h3",
  },
];

export default function HomePage() {
  const [progress, update] = useState({
    total: 0,
    correct: 0,
    advanced: false,
  });
  const [index, setIndex] = useState(0);
  const [answers, setAnswers] = useState<(number | null)[]>([null, null, null]);
  const [done, setDone] = useState(false);
  const [recommendations, setRecommendations] = useState<Recommendation[]>([]);
  const [resourceState, setResourceState] = useState<
    "loading" | "ready" | "error"
  >("loading");
  useEffect(() => {
    let active = true;
    api
      .getProfile()
      .then((p) => {
        const advanced = (p.scores?.algebra ?? 0) >= 80;
        if (active)
          update({
            total: p.total_questions,
            correct: p.correct_count,
            advanced,
          });
        return api.getRecommendations(
          advanced ? "calculus" : "algebra",
          "high_school",
        );
      })
      .then((r) => {
        if (active) {
          setRecommendations(r.recommendations);
          setResourceState("ready");
        }
      })
      .catch(() => {
        if (active) setResourceState("error");
      });
    return () => {
      active = false;
    };
  }, []);
  const firstOption = useRef<HTMLButtonElement>(null);
  const resultHeading = useRef<HTMLHeadingElement>(null);
  function focusNext(ref: React.RefObject<HTMLElement | null>) {
    requestAnimationFrame(() => ref.current?.focus());
  }
  function next() {
    if (answers[index] === null) return;
    if (index === PREVIEW.length - 1) {
      setDone(true);
      focusNext(resultHeading);
    } else {
      setIndex(index + 1);
      focusNext(firstOption);
    }
  }
  function restart() {
    setIndex(0);
    setAnswers([null, null, null]);
    setDone(false);
    focusNext(firstOption);
  }
  return (
    <div className="eb-home">
      <section className="eb-intro">
        <div>
          <h1>
            先認識自己，
            <br />
            再決定怎麼學。
          </h1>
          <p className="eb-lead">
            探索自己的興趣，找到適合的學習資源。遇到不懂的數學題，就請小雞陪你一起解。
          </p>
          <a
            className="eb-primary"
            href="#assessment"
            onClick={() => focusNext(done ? resultHeading : firstOption)}
          >
            試做興趣測驗
          </a>
          <p className="eb-quiet">正式 RIASEC 測驗共 30 題，約 5–8 分鐘。</p>
        </div>
        <section
          className="eb-exercise"
          id="assessment"
          aria-labelledby="exercise-title"
        >
          <div className="eb-exercise-head">
            <span id="exercise-title">興趣測驗試做</span>
            <span>
              {done ? "3 題已完成" : `第 ${index + 1} / ${PREVIEW.length} 題`}
            </span>
          </div>
          <div
            className="eb-progress"
            role="progressbar"
            aria-label="試做進度"
            aria-valuemin={0}
            aria-valuemax={3}
            aria-valuenow={done ? 3 : index + 1}
          >
            <span
              style={{ width: `${((index + 1) / PREVIEW.length) * 100}%` }}
            />
          </div>
          {done ? (
            <div className="eb-result">
              <h2 ref={resultHeading} tabIndex={-1}>
                試做完成
              </h2>
              <p>這三題只供體驗，不會產生性向分析，也不會儲存答案。</p>
              <div className="eb-result-actions">
                <Link className="eb-primary" href="/assessment">
                  開始正式測驗
                </Link>
                <button className="eb-back" onClick={restart}>
                  重新試做
                </button>
              </div>
            </div>
          ) : (
            <>
              <h2 className="eb-question" aria-live="polite">
                {PREVIEW[index].text}
              </h2>
              <div className="eb-scale" role="group" aria-label="同意程度">
                {SCALE.map((label, i) => (
                  <button
                    ref={i === 0 ? firstOption : undefined}
                    key={label}
                    aria-pressed={answers[index] === i + 1}
                    aria-label={`${i + 1} ${label}`}
                    onClick={() =>
                      setAnswers((old) =>
                        old.map((v, j) => (j === index ? i + 1 : v)),
                      )
                    }
                  >
                    {i + 1}
                  </button>
                ))}
              </div>
              <div className="eb-ends">
                <span>非常不同意</span>
                <span>非常同意</span>
              </div>
              <div className="eb-exercise-foot">
                <button
                  className="eb-back"
                  disabled={index === 0}
                  onClick={() => setIndex(index - 1)}
                >
                  上一題
                </button>
                <button
                  className="eb-next"
                  disabled={answers[index] === null}
                  onClick={next}
                >
                  {index === 2 ? "完成試做" : "下一題"}
                </button>
              </div>
            </>
          )}
        </section>
      </section>
      <div className="eb-below">
        <section>
          <h2>你也可以直接開始學習</h2>
          {TASKS.map((task) => (
            <Link className="eb-task" key={task.href} href={task.href}>
              <svg
                viewBox="0 0 32 32"
                fill="none"
                stroke="currentColor"
                strokeWidth="1.8"
                aria-hidden="true"
              >
                <path d={task.path} />
                {task.href === "/math" && (
                  <path d="M5 16h23M17 4v23" opacity=".35" />
                )}
              </svg>
              <div>
                <h3>{task.title}</h3>
                <p>{task.description}</p>
              </div>
            </Link>
          ))}
        </section>
        <section>
          <h2>我的學習紀錄</h2>
          <div className="eb-record">
            <h3>
              {progress.total
                ? "已練習 " +
                  progress.total +
                  " 題，答對 " +
                  progress.correct +
                  " 題"
                : "從第一次探索開始"}
            </h3>
            <p>
              完成正式測驗後，可以查看自己的興趣類型。累積練習紀錄後，再查看數學能力分析。
            </p>
            <div className="eb-record-links">
              <Link href="/assessment">正式興趣測驗</Link>
              <Link href="/profile">學習能力</Link>
            </div>
          </div>
          <div className="eb-types" aria-label="RIASEC 六種興趣類型">
            {TYPES.map(([code, name]) => (
              <span key={code}>
                <b>{code}</b>
                {name}
              </span>
            ))}
          </div>
        </section>
      </div>
      <section className="eb-recommendations" aria-labelledby="resource-title">
        <h2 id="resource-title">
          {progress.advanced ? "進階微積分" : "高中代數"}推薦資源
        </h2>
        <p>
          {progress.advanced
            ? "代數正確率達八成，試著用導數找頂點。"
            : "先從代數開始，累積三題且達八成後推薦微積分。"}
        </p>
        {resourceState === "loading" ? (
          <p role="status">載入教材中…</p>
        ) : resourceState === "error" ? (
          <p>
            暫時無法載入推薦。<Link href="/resources">前往教育資源</Link>
          </p>
        ) : recommendations.length === 0 ? (
          <p>
            目前沒有推薦教材。<Link href="/resources">瀏覽教育資源</Link>
          </p>
        ) : (
          <ul>
            {recommendations.slice(0, 4).map((r) => (
              <li key={r.id}>
                <a
                  href={r.source_url}
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  {r.title}
                </a>
                <p>
                  {r.source_name} · {progress.advanced ? "微積分" : "代數"}
                </p>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}
