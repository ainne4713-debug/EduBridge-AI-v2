"use client";
import { studentFetch } from "@/lib/student";
import { useState, useEffect, useRef } from "react";
import { Bell, BookOpen, Megaphone, X } from "lucide-react";

const API_BASE =
  process.env.NEXT_PUBLIC_API_URL !== undefined
    ? process.env.NEXT_PUBLIC_API_URL
    : "http://127.0.0.1:8136";

interface Notification {
  id: string;
  type: "resource" | "activity";
  title: string;
  time: string;
}

export function Topbar({ title }: { title: string }) {
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    // Fetch recent resources and activities added today

    Promise.all([
      studentFetch(`${API_BASE}/api/resources`)
        .then((r) => r.json())
        .catch(() => []),
      studentFetch(`${API_BASE}/api/activities?limit=50`)
        .then((r) => r.json())
        .catch(() => []),
    ]).then(([resources, activities]) => {
      const notifs: Notification[] = [];

      // Recent resources (last 10)
      if (Array.isArray(resources)) {
        resources
          .slice(-10)
          .reverse()
          .forEach((r: { id: number; title: string; updated_at?: string }) => {
            notifs.push({
              id: `res-${r.id}`,
              type: "resource",
              title: r.title,
              time: r.updated_at
                ? new Date(r.updated_at).toLocaleDateString("zh-TW")
                : "最近",
            });
          });
      }

      // Recent activities (last 10)
      if (Array.isArray(activities)) {
        activities
          .slice(0, 10)
          .forEach((a: { id: number; title: string; created_at?: string }) => {
            notifs.push({
              id: `act-${a.id}`,
              type: "activity",
              title: a.title,
              time: a.created_at
                ? new Date(a.created_at).toLocaleDateString("zh-TW")
                : "最近",
            });
          });
      }

      setNotifications(notifs.slice(0, 15));
    });
  }, []);

  // Close dropdown on outside click
  useEffect(() => {
    function handleClick(e: MouseEvent) {
      if (ref.current && !ref.current.contains(e.target as Node))
        setOpen(false);
    }
    document.addEventListener("mousedown", handleClick);
    return () => document.removeEventListener("mousedown", handleClick);
  }, []);

  return (
    <div className="eb-page-heading">
      <h1>{title}</h1>
      {/* Notification Bell */}
      <div className="relative" ref={ref}>
        <button
          className="p-2 rounded-lg hover:bg-gray-100 relative"
          onClick={() => setOpen(!open)}
          aria-label="最新推送"
          aria-expanded={open}
        >
          <Bell className="w-5 h-5 text-gray-600" />
          {notifications.length > 0 && (
            <span className="absolute top-1 right-1 w-2.5 h-2.5 bg-red-500 rounded-full border-2 border-white" />
          )}
        </button>

        {/* Dropdown */}
        {open && (
          <div className="absolute right-0 top-full mt-2 w-80 max-w-[calc(100vw-3rem)] bg-white rounded-md border border-gray-200 overflow-hidden z-50">
            <div className="flex items-center justify-between px-4 py-3 border-b border-gray-100">
              <h3 className="text-sm font-semibold text-gray-800">最新推送</h3>
              <button
                onClick={() => setOpen(false)}
                aria-label="關閉通知"
                className="p-1 hover:bg-gray-100 rounded-lg"
              >
                <X className="w-4 h-4 text-gray-400" />
              </button>
            </div>
            <div className="max-h-80 overflow-y-auto">
              {notifications.length === 0 ? (
                <div className="px-4 py-8 text-center text-sm text-gray-400">
                  目前沒有新通知
                </div>
              ) : (
                notifications.map((n) => (
                  <div
                    key={n.id}
                    className="flex items-start gap-3 px-4 py-3 hover:bg-gray-50 border-b border-gray-50 last:border-0"
                  >
                    <div
                      className={`w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0 ${
                        n.type === "resource" ? "bg-blue-100" : "bg-amber-100"
                      }`}
                    >
                      {n.type === "resource" ? (
                        <BookOpen className="w-4 h-4 text-blue-600" />
                      ) : (
                        <Megaphone className="w-4 h-4 text-amber-600" />
                      )}
                    </div>
                    <div className="min-w-0 flex-1">
                      <p className="text-xs font-medium text-gray-800 line-clamp-2">
                        {n.title}
                      </p>
                      <p className="text-[10px] text-gray-400 mt-0.5">
                        {n.type === "resource" ? "教育資源" : "活動推送"} ·{" "}
                        {n.time}
                      </p>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
