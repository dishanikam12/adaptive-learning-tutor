import { BrowserRouter, Routes, Route, Link, NavLink, useNavigate } from "react-router-dom";
import Onboarding from "./pages/Onboarding";
import Dashboard from "./pages/Dashboard";
import Session from "./pages/Session";
import "./App.css";

function ResetProgress() {
  const navigate = useNavigate();
  function handleReset() {
    if (window.confirm("Clear your progress and start over? This cannot be undone.")) {
      localStorage.removeItem("tutor_user_id");
      navigate("/", { replace: true });
    }
  }
  return (
    <button type="button" onClick={handleReset} className="header-reset">
      Reset progress
    </button>
  );
}

function App() {
  return (
    <BrowserRouter>
      <div className="app">
        <header className="header">
          <Link to="/" className="logo">Adaptive Tutor</Link>
          <nav>
            <NavLink to="/" end>Start</NavLink>
            <NavLink to="/dashboard">Dashboard</NavLink>
            <NavLink to="/session">Session</NavLink>
          </nav>
          <div className="header-actions">
            {localStorage.getItem("tutor_user_id") && <ResetProgress />}
          </div>
        </header>
        <main>
          <Routes>
            <Route path="/" element={<Onboarding />} />
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/session" element={<Session />} />
          </Routes>
        </main>
        <footer className="footer">
          <span>Adaptive Tutor — personalized learning with an AI that adapts to you.</span>
        </footer>
      </div>
    </BrowserRouter>
  );
}

export default App;
