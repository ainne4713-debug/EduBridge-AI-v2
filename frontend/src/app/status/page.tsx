"use client";
import { useState, useEffect } from "react";
import { base } from "@/lib/student";
export default function Status() {
  const [state, set] = useState("檢查中…"),
    [model, setModel] = useState("尚未確認");
  function check() {
    set("檢查中…");
    fetch(base + "/health", { cache: "no-store" })
      .then((r) => {
        if (!r.ok) throw Error();
        return r.json();
      })
      .then((d) => {
        set("連線正常");
        setModel(
          d.tutor ? "已設定 " + d.tutor + "，請至實驗室實測" : "僅檢索教材",
        );
      })
      .catch(() => {
        set("無法連線");
        setModel("尚未確認");
      });
  }
  useEffect(check, []);
  return (
    <section className="studio sheet max-w-2xl">
      <h2>服務檢查</h2>
      {[
        ["網頁介面", "已載入"],
        ["FastAPI 與資料庫", state],
        ["解說模型", model],
      ].map(([k, v]) => (
        <div
          key={k}
          className="flex flex-wrap gap-4 justify-between py-5 border-b"
        >
          <b>{k}</b>
          <span>{v}</span>
        </div>
      ))}
      <button className="sub mt-5" onClick={check}>
        重新檢查
      </button>
    </section>
  );
}
