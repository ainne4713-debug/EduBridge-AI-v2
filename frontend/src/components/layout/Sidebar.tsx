"use client";
import { studentFetch } from "@/lib/student";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/cn";
import {
  ChartSpline,
  LayoutDashboard,
  ClipboardList,
  Calculator,
  BookOpen,
  BarChart3,
  History,
  Activity,
  X,
  Megaphone,
} from "lucide-react";
import { ChickLogo } from "@/components/ui/ChickLogo";
import { useEffect, useState } from "react";

const NAV_ITEMS = [
  { href: "/", label: "學習總覽", icon: LayoutDashboard },
  { href: "/lab", label: "函數實驗室", icon: ChartSpline },
  { href: "/assessment", label: "性向測驗", icon: ClipboardList },
  { href: "/math", label: "小雞解題", icon: Calculator },
  { href: "/resources", label: "教育資源", icon: BookOpen },
  { href: "/activities", label: "活動探索", icon: Megaphone },
  { href: "/profile", label: "學習能力", icon: BarChart3 },
  { href: "/history", label: "學習紀錄", icon: History },
  { href: "/status", label: "系統狀態", icon: Activity },
];

export function Sidebar({
  open,
  onClose,
}: {
  open: boolean;
  onClose: () => void;
}) {
  const pathname = usePathname();
  const [backendOk, setBackendOk] = useState<boolean | null>(null);

  useEffect(() => {
    studentFetch(
      (process.env.NEXT_PUBLIC_API_URL !== undefined
        ? process.env.NEXT_PUBLIC_API_URL
        : "http://127.0.0.1:8136") + "/health",
    )
      .then((r) => (r.ok ? setBackendOk(true) : setBackendOk(false)))
      .catch(() => setBackendOk(false));
  }, []);

  return (
    <>
      {open && (
        <div
          className="fixed inset-0 bg-black/30 z-40 lg:hidden"
          onClick={onClose}
        />
      )}
      <aside
        className={cn(
          "fixed top-0 left-0 z-50 h-full w-64 bg-white text-slate-900 border-r border-slate-200 flex flex-col transition-transform duration-300 lg:translate-x-0",
          open ? "translate-x-0" : "-translate-x-full",
        )}
      >
        {/* Logo */}
        <div className="flex items-center gap-3 px-6 py-5 border-b border-slate-100">
          <div className="w-10 h-10 bg-blue-700 rounded-xl flex items-center justify-center shadow-md shadow-blue-500/20">
            <ChickLogo className="w-7 h-7" />
          </div>
          <span className="text-lg font-bold tracking-wide">
            EduBridge <small className="text-blue-700">2.0</small>
          </span>
          <button
            aria-label="關閉選單"
            className="ml-auto lg:hidden"
            onClick={onClose}
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Navigation */}
        <nav className="flex-1 py-4 px-3 space-y-1 overflow-y-auto">
          {NAV_ITEMS.map((item) => {
            const active = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                onClick={onClose}
                className={cn(
                  "flex items-center gap-3 px-4 py-2.5 rounded-xl text-sm font-medium transition-colors",
                  active
                    ? "bg-blue-50 text-blue-700 font-bold"
                    : "text-slate-600 hover:bg-blue-50",
                )}
              >
                <item.icon className="w-5 h-5 flex-shrink-0" />
                {item.label}
              </Link>
            );
          })}

          {/* Activity section removed - use /activities page instead */}
        </nav>

        {/* Status */}
        <div className="px-5 py-4 border-t border-slate-100 space-y-2 text-xs">
          <StatusDot label="學習服務" ok={backendOk} />
        </div>
      </aside>
    </>
  );
}

function StatusDot({ label, ok }: { label: string; ok: boolean | null }) {
  return (
    <div className="flex items-center gap-2">
      <span
        className={cn(
          "w-2 h-2 rounded-full",
          ok === null ? "bg-gray-500" : ok ? "bg-emerald-400" : "bg-red-400",
        )}
      />
      <span className="text-slate-400">{label}</span>
    </div>
  );
}

function ActivityItem({
  emoji,
  text,
  time,
}: {
  emoji: string;
  text: string;
  time: string;
}) {
  return (
    <div className="flex items-start gap-2 px-2 py-1.5 rounded-lg hover:bg-slate-800/50 transition-colors">
      <span className="text-sm flex-shrink-0">{emoji}</span>
      <div className="min-w-0 flex-1">
        <p className="text-xs text-slate-300 truncate">{text}</p>
        <p className="text-[10px] text-slate-500">{time}</p>
      </div>
    </div>
  );
}

function NavActivity({ text, dot }: { text: string; dot: string }) {
  return (
    <div className="flex items-center gap-3 px-4 py-2 rounded-xl text-slate-500 text-xs">
      <span className={cn("w-2 h-2 rounded-full flex-shrink-0", dot)} />
      <span className="truncate">{text}</span>
    </div>
  );
}

const CAT_DOTS: Record<string, string> = {
  competition: "bg-amber-400",
  workshop: "bg-cyan-400",
  scholarship: "bg-emerald-400",
  event: "bg-purple-400",
};

function ActivityFeed() {
  const [items, setItems] = useState<
    { title: string; category: string; source_url: string }[]
  >([]);

  useEffect(() => {
    const base =
      process.env.NEXT_PUBLIC_API_URL !== undefined
        ? process.env.NEXT_PUBLIC_API_URL
        : "http://127.0.0.1:8136";
    studentFetch(`${base}/api/activities?limit=6`)
      .then((r) => r.json())
      .then((data) => {
        if (Array.isArray(data)) setItems(data);
      })
      .catch(() => {});
  }, []);

  if (items.length === 0) return null;

  return (
    <div className="space-y-0.5">
      {items.map((item, i) => (
        <a
          key={i}
          href={item.source_url}
          target="_blank"
          rel="noopener noreferrer"
          className="flex items-center gap-3 px-4 py-2 rounded-xl text-slate-400 hover:text-slate-200 hover:bg-slate-800 text-xs transition-colors"
        >
          <span
            className={cn(
              "w-2 h-2 rounded-full flex-shrink-0",
              CAT_DOTS[item.category] || "bg-slate-500",
            )}
          />
          <span className="truncate">{item.title}</span>
        </a>
      ))}
    </div>
  );
}
