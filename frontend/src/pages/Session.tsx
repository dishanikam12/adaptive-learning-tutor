import { useEffect, useState, useRef } from "react";
import { Link, useNavigate } from "react-router-dom";
import { sessionStart, sessionRespond, type QuizQuestion } from "../api";
import "./Session.css";

function useSessionTimer(active: boolean) {
  const [elapsed, setElapsed] = useState(0);
  const ref = useRef<number | null>(null);
  useEffect(() => {
    if (!active) return;
    const start = Date.now();
    ref.current = window.setInterval(() => {
      setElapsed(Math.floor((Date.now() - start) / 1000));
    }, 1000);
    return () => {
      if (ref.current) clearInterval(ref.current);
    };
  }, [active]);
  return elapsed;
}

function formatTime(sec: number) {
  const m = Math.floor(sec / 60);
  const s = sec % 60;
  return `${m}:${s.toString().padStart(2, "0")}`;
}

export default function Session() {
  const navigate = useNavigate();
  const [userId, setUserId] = useState<string | null>(null);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<{ role: "user" | "assistant"; text: string }[]>([]);
  const [quiz, setQuiz] = useState<{ questions: QuizQuestion[] } | null>(null);
  const [quizAnswers, setQuizAnswers] = useState<Record<string, string>>({});
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [started, setStarted] = useState(false);

  const elapsed = useSessionTimer(started && !!sessionId);

  useEffect(() => {
    const id = localStorage.getItem("tutor_user_id");
    if (!id) {
      navigate("/");
      return;
    }
    setUserId(id);
  }, [navigate]);

  async function startSession() {
    if (!userId) return;
    setError("");
    setLoading(true);
    try {
      const data = await sessionStart(userId);
      setSessionId(data.session_id);
      setMessages([{ role: "assistant", text: data.message }]);
      setQuiz(data.quiz);
      setStarted(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to start session");
    } finally {
      setLoading(false);
    }
  }

  function endSession() {
    if (window.confirm("End this session and return to the dashboard?")) {
      navigate("/dashboard");
    }
  }

  async function sendMessage(e: React.FormEvent) {
    e.preventDefault();
    if (!sessionId) return;
    const text = input.trim();

    if (quiz && quiz.questions.length > 0) {
      const answers = quiz.questions.map((q) => quizAnswers[q.id] ?? "");
      setInput("");
      setMessages((m) => [...m, { role: "user", text: `Quiz answers: ${answers.join(", ")}` }]);
      setLoading(true);
      setError("");
      try {
        const data = await sessionRespond(sessionId, "", answers);
        setMessages((m) => [...m, { role: "assistant", text: data.message }]);
        setQuiz(data.quiz ?? null);
        setQuizAnswers({});
      } catch (err) {
        setError(err instanceof Error ? err.message : "Send failed");
      } finally {
        setLoading(false);
      }
      return;
    }

    if (!text) return;
    setInput("");
    setMessages((m) => [...m, { role: "user", text }]);
    setLoading(true);
    setError("");
    try {
      const data = await sessionRespond(sessionId, text);
      setMessages((m) => [...m, { role: "assistant", text: data.message }]);
      setQuiz(data.quiz ?? null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Send failed");
    } finally {
      setLoading(false);
    }
  }

  if (!userId) return null;

  if (!started) {
    return (
      <div className="session session-start">
        <div className="session-intro card">
          <h1>Learning session</h1>
          <p className="session-desc">
            The tutor will teach one concept, then give you a short quiz. Take your time and ask questions.
          </p>
          {error && <p className="error">{error}</p>}
          <button onClick={startSession} disabled={loading} className="btn primary">
            {loading ? <span className="spinner" /> : null}
            {loading ? "Starting…" : "Start session"}
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="session session-active">
      <div className="session-toolbar">
        <Link to="/dashboard" className="toolbar-back">← Dashboard</Link>
        <div className="toolbar-meta">
          <span className="session-timer" title="Session time">
            ⏱ {formatTime(elapsed)}
          </span>
          <button type="button" onClick={endSession} className="btn secondary btn-sm">
            End session
          </button>
        </div>
      </div>

      <div className="messages">
        {messages.map((m, i) => (
          <div key={i} className={`msg ${m.role}`}>
            {m.text}
          </div>
        ))}
      </div>

      {quiz && quiz.questions.length > 0 && (
        <section className="quiz-section card">
          <h3>Quiz</h3>
          <p className="quiz-instruction">Answer below, then click Submit quiz.</p>
          {quiz.questions.map((q, idx) => (
            <div key={q.id} className="quiz-q">
              <p className="quiz-question"><span className="quiz-num">{idx + 1}.</span> {q.question}</p>
              {q.type === "mcq" && q.options ? (
                <ul className="quiz-options">
                  {q.options.map((opt, j) => (
                    <li key={j}>
                      <label>
                        <input
                          type="radio"
                          name={q.id}
                          value={opt}
                          checked={quizAnswers[q.id] === opt}
                          onChange={() => setQuizAnswers((a) => ({ ...a, [q.id]: opt }))}
                        />
                        {opt}
                      </label>
                    </li>
                  ))}
                </ul>
              ) : (
                <input
                  type="text"
                  className="quiz-open-input"
                  value={quizAnswers[q.id] ?? ""}
                  onChange={(e) => setQuizAnswers((a) => ({ ...a, [q.id]: e.target.value }))}
                  placeholder="Your answer"
                />
              )}
            </div>
          ))}
        </section>
      )}

      <form onSubmit={sendMessage} className="session-input-form">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder={quiz ? "Optional: add a comment, or submit quiz above" : "Ask a question or reply…"}
          disabled={loading}
        />
        <button type="submit" className="btn primary" disabled={loading}>
          {loading ? <span className="spinner" /> : null}
          {loading ? "…" : quiz ? "Submit quiz" : "Send"}
        </button>
      </form>
      {error && <p className="error">{error}</p>}
    </div>
  );
}
