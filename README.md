# Adaptive Learning Tutor

A personal AI tutor that builds a structured learning plan, delivers content, tests your understanding, and adapts based on your performance across multiple sessions. Built with Claude (Anthropic), FastAPI, and React.

![Adaptive Tutor](https://img.shields.io/badge/React-18+-61DAFB?logo=react)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python)

---

## Features

| Feature | Description |
|--------|-------------|
| **Onboarding** | Set your topic, goal, current level, and time per week. Answer a few diagnostic questions so the tutor can tailor your plan. |
| **Personalized curriculum** | Multi-week curriculum broken into modules and concepts, generated from your goals and level. |
| **Learning sessions** | One concept per session: clear explanation, analogies, examples, then a short quiz (MCQ + open-ended). |
| **Adaptive logic** | Tracks weak areas and knowledge gaps, revisits them automatically, and adjusts pace based on your performance. |
| **Progress dashboard** | Visual progress bar, sessions completed, time spent, areas to revisit, and full curriculum view. |
| **Resource curation** | Optional web search (Tavily) for up-to-date papers, videos, and docs per module. |
| **Demo mode** | If the API is unavailable (e.g. no credits), the app runs with mock responses so you can try the full flow. |

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| **Frontend** | React 19, TypeScript, Vite, React Router |
| **Backend** | Python 3.10+, FastAPI |
| **AI** | Anthropic Claude API (tool use, multi-turn) |
| **Storage** | JSON file-based (one file per user); easy to swap for SQLite/DB |
| **Tools** | Tavily (optional) for web search |

---

## Quick Start

### Prerequisites

- **Node.js** 18+ and **npm**
- **Python** 3.10 or 3.11+
- **Anthropic API key** — [Get one here](https://console.anthropic.com) (required for the live tutor; app has demo mode without it)

### 1. Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/adaptive-learning-tutor.git
cd adaptive-learning-tutor
```

### 2. Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and set your Anthropic key:

```env
ANTHROPIC_API_KEY=sk-ant-...
```

Start the API:

```bash
uvicorn app.main:app --reload
```

API runs at **http://localhost:8000** · Docs: **http://localhost:8000/docs**

### 3. Frontend

In a new terminal:

```bash
cd frontend
npm install
npm run dev
```

App runs at **http://localhost:5173**

### 4. Use the app

1. Open **http://localhost:5173**
2. Complete onboarding (topic, goal, level, hours per week)
3. Answer the diagnostic questions
4. View your curriculum on the **Dashboard**
5. Start a **Session** to learn the next concept and take the quiz

---

## Project structure

```
adaptive-learning-tutor/
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI app, routes
│   │   ├── agent/           # Claude tutor, prompts, tool loop
│   │   ├── tools/           # get_progress, save_curriculum, search_web, etc.
│   │   ├── storage/         # JSON-backed user progress
│   │   └── demo.py          # Mock responses when API unavailable
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── pages/           # Onboarding, Dashboard, Session
│   │   ├── App.tsx
│   │   └── api.ts           # API client
│   ├── package.json
│   └── .env.example
├── docs/
│   └── ARCHITECTURE.md      # Data model, agent flow, API contract
├── .gitignore
├── LICENSE
└── README.md
```

---

## Environment variables

| Variable | Required | Description |
|----------|----------|-------------|
| `ANTHROPIC_API_KEY` | Yes (for live tutor) | From [console.anthropic.com](https://console.anthropic.com). Without it, demo mode is used. |
| `TAVILY_API_KEY` | No | From [tavily.com](https://tavily.com). Enables real web search for resource recommendations. |
| `VITE_API_URL` | No | Frontend: API base URL (default `http://localhost:8000`). |

---

## Why this project

- **Multi-turn memory** — Progress and curriculum persist across sessions.
- **Planning & reasoning** — The agent structures a learning path, not just one-off answers.
- **Tool use** — Web search and persistent storage show real agent tool integration.
- **Adaptive behavior** — Pace and content change based on quiz results and knowledge gaps.
- **Portfolio-ready** — Clear value, modern stack, and a complete user flow.

---

## License

MIT — see [LICENSE](LICENSE).
