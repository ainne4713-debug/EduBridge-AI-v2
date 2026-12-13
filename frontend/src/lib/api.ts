import { studentFetch } from "@/lib/student";
const API_BASE =
  process.env.NEXT_PUBLIC_API_URL !== undefined
    ? process.env.NEXT_PUBLIC_API_URL
    : "http://127.0.0.1:8136";

export interface ClassifyResponse {
  subject: string;
  category: string;
  subtype: string;
  confidence: number;
}

export interface SolveResponse {
  category: string;
  subtype: string;
  answer: string[];
  steps: string[];
  verified: boolean;
  status?: string;
  warning?: string;
  recommended_topics: string[];
}

export interface Resource {
  id: number;
  title: string;
  description?: string;
  subject: string;
  topic: string;
  difficulty: string;
  language: string;
  source_name: string;
  source_url: string;
  content_type: string;
  duration_minutes?: number;
  prerequisites?: string;
  updated_at: string;
}

export interface CategoryDetail {
  score: number | null;
  attempted_count: number;
  correct_count: number;
  status: "no_data" | "insufficient" | "ready";
}

export interface LearningProfile {
  scores: Record<string, number>;
  categories: Record<string, CategoryDetail>;
  total_questions: number;
  correct_count: number;
}

export interface Recommendation {
  id: number;
  title: string;
  difficulty: string;
  reason: string;
  source_name: string;
  source_url: string;
  content_type: string;
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await studentFetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const err = await res.text();
    throw new Error(`API Error ${res.status}: ${err}`);
  }
  return res.json();
}

export const api = {
  health: () => request<{ status: string; service: string }>("/health"),

  classify: (question: string) =>
    request<ClassifyResponse>("/api/math/classify", {
      method: "POST",
      body: JSON.stringify({ question }),
    }),

  solve: (question: string, student_level: string) =>
    request<SolveResponse>("/api/math/solve", {
      method: "POST",
      body: JSON.stringify({ question, student_level }),
    }),

  getResources: () => request<Resource[]>("/api/resources"),

  searchResources: (params: {
    keyword?: string;
    subject?: string;
    topic?: string;
    difficulty?: string;
    language?: string;
  }) => {
    const q = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => v && q.set(k, v));
    return request<Resource[]>(`/api/resources/search?${q}`);
  },

  getProfile: () => request<LearningProfile>("/api/learning/profile"),

  getRecommendations: (category: string, student_level: string) =>
    request<{ recommendations: Recommendation[] }>("/api/recommendations", {
      method: "POST",
      body: JSON.stringify({ category, student_level }),
    }),

  createLearningRecord: (record: {
    question: string;
    category: string;
    subtype?: string;
    correct?: boolean;
    error_type?: string;
    hint_count?: number;
    time_spent?: number;
  }) =>
    request<unknown>("/api/learning/records", {
      method: "POST",
      body: JSON.stringify(record),
    }),
};
