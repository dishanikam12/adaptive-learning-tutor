import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { onboard, onboardContinue, type OnboardingInput } from "../api";
import "./Onboarding.css";

const STEPS = [
  { id: "form", label: "Your goals", step: 1 },
  { id: "chat", label: "Quick check", step: 2 },
  { id: "done", label: "Your plan", step: 3 },
];

export default function Onboarding() {
  const navigate = useNavigate();
  const [step, setStep] = useState<"form" | "chat">("form");
  const [form, setForm] = useState<OnboardingInput>({
    topic: "",
    goal: "",
    level: "beginner",
    hours_per_week: 2,
  });
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [userId, setUserId] = useState<string | null>(null);
  const [messages, setMessages] = useState<{ role: "user" | "assistant"; text: string }[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const stepIndex = step === "form" ? 0 : 1;

  async function handleSubmitForm(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const data = await onboard(form);
      setSessionId(data.session_id);
      setUserId(data.user_id);
      setMessages([{ role: "assistant", text: data.message }]);
      setStep("chat");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Onboarding failed");
    } finally {
      setLoading(false);
    }
  }

  async function handleSendMessage(e: React.FormEvent) {
    e.preventDefault();
    if (!input.trim() || !sessionId) return;
    const userText = input.trim();
    setInput("");
    setMessages((m) => [...m, { role: "user", text: userText }]);
    setLoading(true);
    setError("");
    try {
      const data = await onboardContinue(sessionId, userText);
      setMessages((m) => [...m, { role: "assistant", text: data.message }]);
      if (data.curriculum && userId) {
        localStorage.setItem("tutor_user_id", userId);
        setTimeout(() => navigate("/dashboard"), 1500);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Send failed");
    } finally {
      setLoading(false);
    }
  }

  if (step === "form") {
    return (
      <div className="onboarding">
        <div className="onboarding-hero">
          <h1>Learn anything, your way</h1>
          <p className="hero-subtitle">
            Get a personalized curriculum and an AI tutor that adapts to your level and pace.
          </p>
        </div>
        <div className="steps">
          {STEPS.slice(0, 2).map((s, i) => (
            <span key={s.id} className={i <= stepIndex ? "active" : ""}>
              {s.step}. {s.label}
            </span>
          ))}
        </div>
        <section className="onboard-form-section card">
          <h2>1. Your goals</h2>
          <p className="subtitle">We’ll use this to build your learning plan.</p>
          <form onSubmit={handleSubmitForm} className="onboard-form">
            <label>
              What do you want to learn?
              <input
                required
                value={form.topic}
                onChange={(e) => setForm((f) => ({ ...f, topic: e.target.value }))}
                placeholder="e.g. Kubernetes, Reinforcement Learning, options trading"
              />
            </label>
            <label>
              What’s your goal?
              <input
                required
                value={form.goal}
                onChange={(e) => setForm((f) => ({ ...f, goal: e.target.value }))}
                placeholder="e.g. Pass the CKA exam, build a trading bot"
              />
            </label>
            <div className="form-row">
              <label>
                Current level
                <select
                  value={form.level}
                  onChange={(e) => setForm((f) => ({ ...f, level: e.target.value }))}
                >
                  <option value="beginner">Beginner</option>
                  <option value="intermediate">Intermediate</option>
                  <option value="advanced">Advanced</option>
                </select>
              </label>
              <label>
                Hours per week
                <input
                  type="number"
                  min={0.5}
                  step={0.5}
                  value={form.hours_per_week}
                  onChange={(e) => setForm((f) => ({ ...f, hours_per_week: +e.target.value }))}
                />
              </label>
            </div>
            {error && <p className="error">{error}</p>}
            <button type="submit" className="btn primary" disabled={loading}>
              {loading ? <span className="spinner" /> : null}
              {loading ? "Setting up…" : "Continue"}
            </button>
          </form>
        </section>
      </div>
    );
  }

  return (
    <div className="onboarding chat-step">
      <div className="steps">
        {STEPS.slice(0, 2).map((s, i) => (
          <span key={s.id} className={i <= stepIndex ? "active" : ""}>
            {s.step}. {s.label}
          </span>
        ))}
      </div>
      <section className="card chat-card">
        <h2>2. Quick check</h2>
        <p className="subtitle">A few questions so we can tailor your plan.</p>
        <div className="messages">
          {messages.map((m, i) => (
            <div key={i} className={`msg ${m.role}`}>
              {m.text}
            </div>
          ))}
        </div>
        <form onSubmit={handleSendMessage} className="chat-form">
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Type your answer…"
            disabled={loading}
            autoFocus
          />
          <button type="submit" className="btn primary" disabled={loading}>
            {loading ? <span className="spinner" /> : null}
            {loading ? "Sending…" : "Send"}
          </button>
        </form>
        {error && <p className="error">{error}</p>}
      </section>
    </div>
  );
}
