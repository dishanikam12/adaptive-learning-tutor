# Architecture: Adaptive Learning Tutor Agent

## Overview

The system is a **multi-session tutoring agent** that remembers progress, plans a curriculum, delivers content, quizzes the user, and adapts based on performance. It uses Claude as the “brain,” with tools for web search and persistent storage.

## Components

```
┌─────────────────────────────────────────────────────────────────┐
│  Frontend (React)                                                │
│  - Onboarding form (topic, goal, level, time)                    │
│  - Chat/session UI for tutor messages and quizzes                │
│  - Progress dashboard (modules, scores, gaps, weekly summary)     │
└────────────────────────────┬────────────────────────────────────┘
                               │ HTTP / WebSocket
┌──────────────────────────────▼──────────────────────────────────┐
│  Backend (FastAPI)                                               │
│  - REST: /onboard, /session/start, /session/respond, /progress   │
│  - Session state per user (in-memory or DB)                      │
└────────────────────────────┬────────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│  Agent (Claude)                                                  │
│  - System prompt: tutor persona, curriculum, adaptive rules      │
│  - Tools: get_user_progress, save_progress, search_web          │
│  - Outputs: messages, quiz payloads, curriculum updates          │
└────────────────────────────┬────────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│  Storage + Tools                                                 │
│  - SQLite (or JSON): users, curricula, sessions, quiz results   │
│  - Web search API for resource curation                         │
└─────────────────────────────────────────────────────────────────┘
```

## Data Model (conceptual)

- **User** — id, topic, goal, level, hours_per_week, diagnostic_answers, created_at
- **Curriculum** — user_id, modules[] (title, concepts[], order), generated_at
- **Session** — id, user_id, module_id, concept_id, messages[], started_at, ended_at
- **QuizResult** — session_id, questions[], answers[], scores[], weak_concepts[]
- **Progress** — user_id, completed_modules[], completed_concepts[], quiz_history[], knowledge_gaps[]

The agent reads progress via tools and returns structured updates (e.g. “mark concept X complete,” “add Y to knowledge_gaps”).

## Agent Flow

1. **Onboarding**  
   User submits topic, goal, level, time. Agent may ask 2–3 diagnostic questions (tool: save_answer). Then agent generates a curriculum (tool: save_curriculum) and returns welcome + first module summary.

2. **Learning session**  
   User starts a session for a concept. Agent gets progress (get_user_progress), then sends explanation (with analogies/examples). Agent ends with a quiz (structured block: MCQ + open-ended). User submits answers; agent scores and returns feedback (tool: save_quiz_result, save_progress). Agent decides next step: next concept, revisit weak area, or suggest resources (search_web).

3. **Adaptive logic**  
   Implemented in the agent’s system prompt and tool usage: if quiz scores are low or knowledge_gaps include a concept, the agent schedules revisits; if high, it skips or shortens.

## Tools (agent-facing)

| Tool                 | Purpose                                      |
|----------------------|----------------------------------------------|
| get_user_progress    | Return curriculum, completed items, gaps     |
| save_progress        | Update completed modules/concepts, gaps      |
| save_curriculum      | Store generated multi-week curriculum        |
| save_quiz_result     | Store quiz Q&A and scores                    |
| search_web           | Query for papers, videos, docs per module   |

## Frontend-Backend Contract

- `POST /onboard` — body: { topic, goal, level, hours_per_week }; response: { message, diagnostic_questions?, curriculum? }
- `POST /onboard/diagnostic` — body: { user_id, answers }; response: { message, curriculum }
- `POST /session/start` — body: { user_id, concept_id? }; response: { session_id, message, quiz? }
- `POST /session/respond` — body: { session_id, user_message, quiz_answers? }; response: { message, quiz?, next_concept? }
- `GET /progress/:user_id` — response: { curriculum, completed, scores, gaps, weekly_summary }

Quizzes are structured (e.g. `{ type: "mcq" | "open", question, options?, correct_index? }`) so the frontend can render them and send back answers.

## Why This Works as a Portfolio Piece

- **Multi-turn memory** — Progress and history persist across sessions.
- **Planning** — Curriculum and next-step decisions are explicit.
- **Tool use** — Web search + storage show agent tool integration.
- **Adaptive behavior** — Pace and content change from user performance.
- **Relatable** — Clear “tutor that adapts to me” value.
