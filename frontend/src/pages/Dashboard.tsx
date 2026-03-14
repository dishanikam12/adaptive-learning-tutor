import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { getProgress } from "../api";
import "./Dashboard.css";

export default function Dashboard() {
  const navigate = useNavigate();
  const [data, setData] = useState<Awaited<ReturnType<typeof getProgress>> | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const userId = localStorage.getItem("tutor_user_id");
  useEffect(() => {
    if (!userId) {
      navigate("/");
      return;
    }
    getProgress(userId)
      .then(setData)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [userId, navigate]);

  if (loading) {
    return (
      <div className="dashboard">
        <div className="dashboard-loading">
          <div className="spinner" />
          <p>Loading your progress…</p>
        </div>
      </div>
    );
  }
  if (error) {
    return (
      <div className="dashboard">
        <div className="empty-state">
          <h3>Something went wrong</h3>
          <p>{error}</p>
          <button type="button" className="btn secondary" onClick={() => window.location.reload()}>
            Retry
          </button>
        </div>
      </div>
    );
  }
  if (!data) return null;

  const { curriculum, completed_concept_ids, knowledge_gaps, session_count, total_time_minutes, summary } = data;
  const totalConcepts = summary.total_concepts || 0;
  const completed = summary.completed_concepts || 0;
  const progressPct = totalConcepts > 0 ? Math.round((completed / totalConcepts) * 100) : 0;

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <div>
          <h1>Your progress</h1>
          <p className="dashboard-topic">Learning: <strong>{data.topic}</strong> — {data.goal}</p>
        </div>
      </div>

      <div className="progress-block card">
        <div className="progress-bar-wrap">
          <div className="progress-bar" style={{ width: `${progressPct}%` }} />
        </div>
        <p className="progress-label">{completed} of {totalConcepts || "—"} concepts completed · {progressPct}%</p>
      </div>

      {session_count > 0 && (
        <p className="weekly-summary">
          You’ve completed <strong>{session_count}</strong> session{session_count !== 1 ? "s" : ""} so far. Keep going to build momentum.
        </p>
      )}

      <div className="stats-grid">
        <div className="stat-card card">
          <span className="stat-value">{session_count}</span>
          <span className="stat-label">Sessions</span>
        </div>
        <div className="stat-card card">
          <span className="stat-value">{Math.round(total_time_minutes)}</span>
          <span className="stat-label">Minutes spent</span>
        </div>
        <div className="stat-card card">
          <span className="stat-value">{knowledge_gaps.length}</span>
          <span className="stat-label">Areas to revisit</span>
        </div>
      </div>

      {knowledge_gaps.length > 0 && (
        <section className="dashboard-section">
          <h2>Areas to revisit</h2>
          <p className="section-desc">Focus a session on these to strengthen your understanding.</p>
          <div className="gaps-list">
            {knowledge_gaps.map((g, i) => (
              <div key={i} className="gap-card card">
                <span className="gap-text">{g}</span>
                <Link to="/session" className="btn secondary btn-sm">Practice</Link>
              </div>
            ))}
          </div>
        </section>
      )}

      {curriculum && curriculum.modules.length > 0 ? (
        <section className="dashboard-section">
          <h2>Curriculum</h2>
          <p className="section-desc">Your learning path. Completed concepts are marked.</p>
          <div className="curriculum-list">
            {curriculum.modules.map((mod) => (
              <div key={mod.id} className="module-card card">
                <h3>{mod.title}</h3>
                <ul className="concept-list">
                  {mod.concepts.map((c) => (
                    <li
                      key={c.id}
                      className={completed_concept_ids.includes(c.id) ? "done" : ""}
                    >
                      {completed_concept_ids.includes(c.id) && <span className="check">✓</span>}
                      {c.title}
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </section>
      ) : (
        <section className="dashboard-section">
          <div className="empty-state">
            <h3>No curriculum yet</h3>
            <p>Complete the onboarding steps to generate your plan.</p>
            <Link to="/" className="btn primary">Go to Start</Link>
          </div>
        </section>
      )}

      <div className="dashboard-actions">
        <Link to="/session" className="btn primary btn-lg">
          Start a learning session
        </Link>
      </div>
    </div>
  );
}
