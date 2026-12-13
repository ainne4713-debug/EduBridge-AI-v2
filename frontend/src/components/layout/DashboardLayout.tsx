"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { ChickLogo } from "@/components/ui/ChickLogo";
import { Topbar } from "./Topbar";

const NAV = [
  ["/assessment", "興趣探索"],
  ["/lab", "函數實驗室"],
  ["/math", "小雞解題"],
  ["/resources", "教育資源"],
  ["/activities", "活動資訊"],
];
const TITLES: Record<string, string> = {
  "/assessment": "興趣探索",
  "/lab": "函數實驗室",
  "/math": "小雞解題",
  "/resources": "教育資源",
  "/activities": "活動資訊",
  "/profile": "學習能力",
  "/history": "學習紀錄",
  "/status": "系統狀態",
};

export function DashboardLayout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname().replace(/\/$/, "") || "/";
  const home = pathname === "/";
  return (
    <div className="eb-site">
      <a className="eb-skip" href="#main-content">
        跳至主要內容
      </a>
      <header className="eb-header">
        <Link href="/" className="eb-brand" aria-label="EduBridge AI 首頁">
          <ChickLogo className="eb-brand-logo" />
          <span>EduBridge AI</span>
        </Link>
        <nav aria-label="主要導覽" className="eb-nav">
          {NAV.map(([href, label]) => (
            <Link
              key={href}
              href={href}
              aria-current={pathname === href ? "page" : undefined}
            >
              {label}
            </Link>
          ))}
        </nav>
        <Link
          className="eb-history"
          href="/history"
          aria-current={pathname === "/history" ? "page" : undefined}
        >
          學習紀錄
        </Link>
      </header>
      <main
        id="main-content"
        className={`eb-main ${home ? "eb-home-main" : "eb-inner-main"}`}
      >
        {!home && <Topbar title={TITLES[pathname] || "EduBridge AI"} />}
        {children}
      </main>
      <footer className="eb-footer">
        <Link href="/">EduBridge AI</Link>
        <nav aria-label="其他功能">
          <Link
            href="/profile"
            aria-current={pathname === "/profile" ? "page" : undefined}
          >
            學習能力
          </Link>
          <Link
            href="/status"
            aria-current={pathname === "/status" ? "page" : undefined}
          >
            系統狀態
          </Link>
        </nav>
      </footer>
    </div>
  );
}
