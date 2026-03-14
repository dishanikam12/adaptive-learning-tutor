const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function throwOnNotOk(res: Response): Promise<never> {
  const text = await res.text();
  try {
    const j = JSON.parse(text);
    if (typeof j.detail === "string") throw new Error(j.detail);
  } catch (e) {
    if (e instanceof Error && e.message !== text) throw e;
  }
  throw new Error(text || "Request failed");
}

export type OnboardingInput = {
  topic: string;
  goal: string;
  level: string;
  hours_per_week: number;
};

export type Concept = { id: string; title: string; description?: string };
export type Module = { id: string; title: string; order?: number; concepts: Concept[] };
export type Curriculum = { modules: Module[]; generated_at?: string };

export type QuizQuestion = {
  id: string;
  type: "mcq" | "open";
  question: string;
  options?: string[];
  correct_index?: number;
  correct_answer?: string;
};

export async function onboard(body: OnboardingInput) {
  const res = await fetch(`${API_URL}/onboard`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) await throwOnNotOk(res);
  return res.json() as Promise<{
    session_id: string;
    user_id: string;
    message: string;
    curriculum: Curriculum | null;
  }>;
}

export async function onboardContinue(sessionId: string, userMessage: string) {
  const res = await fetch(`${API_URL}/onboard/continue`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: sessionId, user_message: userMessage }),
  });
  if (!res.ok) await throwOnNotOk(res);
  return res.json() as Promise<{ message: string; curriculum: Curriculum | null }>;
}

export async function sessionStart(userId: string, conceptId?: string) {
  const res = await fetch(`${API_URL}/session/start`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ user_id: userId, concept_id: conceptId ?? null }),
  });
  if (!res.ok) await throwOnNotOk(res);
  return res.json() as Promise<{
    session_id: string;
    message: string;
    quiz: { questions: QuizQuestion[] } | null;
  }>;
}

export async function sessionRespond(
  sessionId: string,
  userMessage: string,
  quizAnswers?: string[]
) {
  const res = await fetch(`${API_URL}/session/respond`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      session_id: sessionId,
      user_message: userMessage,
      quiz_answers: quizAnswers ?? null,
    }),
  });
  if (!res.ok) await throwOnNotOk(res);
  return res.json() as Promise<{
    message: string;
    quiz: { questions: QuizQuestion[] } | null;
  }>;
}

export async function getProgress(userId: string) {
  const res = await fetch(`${API_URL}/progress/${userId}`);
  if (!res.ok) await throwOnNotOk(res);
  return res.json() as Promise<{
    user_id: string;
    topic: string;
    goal: string;
    level: string;
    hours_per_week: number;
    curriculum: Curriculum | null;
    completed_module_ids: string[];
    completed_concept_ids: string[];
    knowledge_gaps: string[];
    quiz_history: unknown[];
    session_count: number;
    total_time_minutes: number;
    summary: { completed_concepts: number; total_concepts: number; sessions: number };
  }>;
}
