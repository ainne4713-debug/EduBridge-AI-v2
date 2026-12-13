import { Badge } from "@/components/ui/Badge";
import { ExternalLink } from "lucide-react";

interface ResourceCardProps {
  title: string;
  source_name: string;
  difficulty: string;
  content_type: string;
  reason: string;
  source_url: string;
}

const DIFFICULTY_MAP: Record<string, { label: string; variant: string }> = {
  beginner: { label: "入門", variant: "success" },
  intermediate: { label: "中級", variant: "warning" },
  advanced: { label: "進階", variant: "error" },
};

const TYPE_ICONS: Record<string, string> = {
  video: "🎬",
  article: "📄",
  exercise: "✏️",
  course: "🎓",
};

export function ResourceCard({
  title,
  source_name,
  difficulty,
  content_type,
  reason,
  source_url,
}: ResourceCardProps) {
  const diff = DIFFICULTY_MAP[difficulty] || {
    label: difficulty,
    variant: "default",
  };
  return (
    <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-5 hover:shadow-md transition-shadow flex flex-col">
      <div className="flex items-start justify-between mb-2">
        <span className="text-2xl">{TYPE_ICONS[content_type] || "📌"}</span>
        <Badge variant={diff.variant}>{diff.label}</Badge>
      </div>
      <h3 className="font-semibold text-gray-800 mb-1 line-clamp-2">{title}</h3>
      <p className="text-xs text-gray-500 mb-3 line-clamp-2">{reason}</p>
      <div className="mt-auto flex items-center justify-between">
        <span className="text-xs text-gray-400">{source_name}</span>
        <a
          href={source_url}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex items-center gap-1 text-xs text-blue-600 hover:text-blue-800 font-medium"
        >
          查看 <ExternalLink className="w-3 h-3" />
        </a>
      </div>
    </div>
  );
}
