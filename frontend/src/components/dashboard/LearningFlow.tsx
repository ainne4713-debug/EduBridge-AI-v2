import { cn } from "@/lib/cn";
import { CheckCircle2, Circle } from "lucide-react";

const STEPS = [
  { label: "性向測驗", done: false },
  { label: "分析潛力", done: false },
  { label: "推送資源", done: false },
  { label: "設定目標", done: false },
  { label: "學習路徑", done: false },
  { label: "AI 助教", done: false },
  { label: "練習回饋", done: false },
];

export function LearningFlow({ currentStep = 0 }: { currentStep?: number }) {
  return (
    <div className="flex flex-wrap gap-2 items-center">
      {STEPS.map((step, i) => (
        <div key={i} className="flex items-center gap-1">
          <div
            className={cn(
              "flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-medium border",
              i < currentStep
                ? "bg-emerald-50 border-emerald-200 text-emerald-700"
                : i === currentStep
                  ? "bg-blue-50 border-blue-300 text-blue-700 ring-2 ring-blue-200"
                  : "bg-gray-50 border-gray-200 text-gray-500",
            )}
          >
            {i < currentStep ? (
              <CheckCircle2 className="w-3.5 h-3.5" />
            ) : (
              <Circle className="w-3.5 h-3.5" />
            )}
            {step.label}
          </div>
          {i < STEPS.length - 1 && (
            <div className="w-4 h-px bg-gray-300 hidden sm:block" />
          )}
        </div>
      ))}
    </div>
  );
}
