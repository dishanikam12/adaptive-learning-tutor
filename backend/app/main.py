from contextlib import asynccontextmanager
from uuid import uuid4

import anthropic
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.agent import run_tutor_turn
from app.demo import (
    mock_curriculum,
    mock_onboard_continue_message,
    mock_onboard_message,
    mock_quiz,
    mock_session_feedback,
    mock_session_message,
)
from app.storage import get_store
from app.storage.models import OnboardingInput


def _use_demo_on_error(e: Exception, fallback):
    """If e is Anthropic APIError, run fallback() and return its result. Otherwise raise."""
    if isinstance(e, anthropic.APIError):
        return fallback()
    raise


class OnboardContinueBody(BaseModel):
    session_id: str
    user_message: str


class SessionRespondBody(BaseModel):
    session_id: str
    user_message: str = ""
    quiz_answers: list[str] | None = None


class SessionStartBody(BaseModel):
    user_id: str
    concept_id: str | None = None

# In-memory session state: session_id -> { user_id, messages, mode, ... }
# In production, use Redis or DB
sessions: dict[str, dict] = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    sessions.clear()


app = FastAPI(title="Adaptive Learning Tutor API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/onboard")
def onboard(body: OnboardingInput):
    """Start onboarding. Returns first message and optional diagnostic questions."""
    user_id = str(uuid4())
    store = get_store(user_id)
    progress = store.load()
    progress.topic = body.topic
    progress.goal = body.goal
    progress.level = body.level
    progress.hours_per_week = body.hours_per_week
    store.save(progress)

    initial_user = (
        f"The user wants to learn: **{body.topic}**. "
        f"Their goal: {body.goal}. Level: {body.level}. Time: {body.hours_per_week} hours per week. "
        "Please introduce yourself briefly and ask your diagnostic questions to assess their current knowledge."
    )
    messages = [{"role": "user", "content": initial_user}]
    try:
        text, new_messages, _ = run_tutor_turn(
            "onboarding",
            messages,
            user_id,
            topic=body.topic,
            goal=body.goal,
            level=body.level,
            hours_per_week=body.hours_per_week,
        )
    except anthropic.APIError as e:
        text = _use_demo_on_error(e, lambda: mock_onboard_message(body.topic, body.goal))
        new_messages = messages + [{"role": "assistant", "content": [{"type": "text", "text": text}]}]
    session_id = str(uuid4())
    sessions[session_id] = {
        "user_id": user_id,
        "messages": new_messages,
        "mode": "onboarding",
        "topic": body.topic,
        "goal": body.goal,
        "level": body.level,
        "hours_per_week": body.hours_per_week,
    }
    return {
        "session_id": session_id,
        "user_id": user_id,
        "message": text,
        "curriculum": None,
    }


@app.post("/onboard/continue")
def onboard_continue(body: OnboardContinueBody):
    """Send diagnostic answers or reply during onboarding."""
    session_id, user_message = body.session_id, body.user_message
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    state = sessions[session_id]
    state["messages"].append({"role": "user", "content": user_message})
    try:
        text, new_messages, _ = run_tutor_turn(
            "onboarding",
            state["messages"],
            state["user_id"],
            topic=state["topic"],
            goal=state["goal"],
            level=state["level"],
            hours_per_week=state["hours_per_week"],
        )
    except anthropic.APIError as e:
        text = _use_demo_on_error(e, lambda: mock_onboard_continue_message(state["topic"]))
        store = get_store(state["user_id"])
        progress = store.load()
        progress.curriculum = mock_curriculum(progress.topic or "your topic")
        store.save(progress)
    else:
        state["messages"] = new_messages
        store = get_store(state["user_id"])
        progress = store.load()
    curriculum = progress.curriculum.model_dump(mode="json") if progress.curriculum else None
    return {
        "message": text,
        "curriculum": curriculum,
    }


@app.post("/session/start")
def session_start(body: SessionStartBody):
    """Start a learning session. Optionally pass concept_id to teach a specific concept."""
    user_id, concept_id = body.user_id, body.concept_id
    store = get_store(user_id)
    progress = store.load()
    if not progress.curriculum:
        raise HTTPException(status_code=400, detail="No curriculum. Complete onboarding first.")

    prompt = "Start a new learning session. Call get_user_progress first, then teach the next concept (or the one I need to revisit)."
    if concept_id:
        prompt += f" Focus on concept_id: {concept_id}."
    messages = [{"role": "user", "content": prompt}]
    try:
        text, new_messages, quiz = run_tutor_turn(
            "session",
            messages,
            user_id,
            topic=progress.topic,
            goal=progress.goal,
            level=progress.level,
            hours_per_week=progress.hours_per_week,
        )
    except anthropic.APIError as e:
        concept_title = "Introduction"
        if progress.curriculum and progress.curriculum.modules and progress.curriculum.modules[0].concepts:
            concept_title = progress.curriculum.modules[0].concepts[0].title
        text = _use_demo_on_error(e, lambda: mock_session_message(progress.topic or "your topic", concept_title))
        new_messages = messages + [{"role": "assistant", "content": [{"type": "text", "text": text}]}]
        quiz = mock_quiz()
    session_id = str(uuid4())
    sessions[session_id] = {
        "user_id": user_id,
        "messages": new_messages,
        "mode": "session",
        "topic": progress.topic,
        "goal": progress.goal,
        "level": progress.level,
        "hours_per_week": progress.hours_per_week,
    }
    return {
        "session_id": session_id,
        "message": text,
        "quiz": quiz,
    }


@app.post("/session/respond")
def session_respond(body: SessionRespondBody):
    """Send a message or quiz answers in an active session."""
    session_id, user_message, quiz_answers = body.session_id, body.user_message, body.quiz_answers
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    state = sessions[session_id]
    if quiz_answers is not None:
        state["messages"].append({
            "role": "user",
            "content": f"Quiz answers from the user: {quiz_answers}. Please score them and give feedback, then save the result and progress.",
        })
    else:
        state["messages"].append({"role": "user", "content": user_message})

    try:
        text, new_messages, quiz = run_tutor_turn(
            "session",
            state["messages"],
            state["user_id"],
            topic=state["topic"],
            goal=state["goal"],
            level=state["level"],
            hours_per_week=state["hours_per_week"],
        )
    except anthropic.APIError as e:
        text = _use_demo_on_error(e, mock_session_feedback)
        quiz = None
    else:
        state["messages"] = new_messages
    return {"message": text, "quiz": quiz}


@app.get("/progress/{user_id}")
def get_progress(user_id: str):
    """Get progress for dashboard."""
    store = get_store(user_id)
    progress = store.load()
    curriculum = progress.curriculum.model_dump(mode="json") if progress.curriculum else None
    completed = len(progress.completed_concept_ids)
    total_concepts = 0
    if progress.curriculum:
        for m in progress.curriculum.modules:
            total_concepts += len(m.concepts)
    return {
        "user_id": user_id,
        "topic": progress.topic,
        "goal": progress.goal,
        "level": progress.level,
        "hours_per_week": progress.hours_per_week,
        "curriculum": curriculum,
        "completed_module_ids": progress.completed_module_ids,
        "completed_concept_ids": progress.completed_concept_ids,
        "knowledge_gaps": progress.knowledge_gaps,
        "quiz_history": progress.quiz_history,
        "session_count": progress.session_count,
        "total_time_minutes": progress.total_time_minutes,
        "summary": {
            "completed_concepts": completed,
            "total_concepts": total_concepts,
            "sessions": progress.session_count,
        },
    }


@app.get("/health")
def health():
    return {"status": "ok"}
