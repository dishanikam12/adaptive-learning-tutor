"""Demo/mock responses when Anthropic API is unavailable (e.g. no credits)."""
from datetime import datetime

from app.storage.models import Concept, Curriculum, Module


def mock_onboard_message(topic: str, goal: str) -> str:
    return f"""Hi! I'm your tutor for **{topic}**. You want to: {goal}.

To tailor your plan, please answer these quick questions:

1. Have you studied or used {topic} before (even a little)?
2. What's the main thing you want to be able to do after this course?

(You're in **demo mode** — the real AI isn't available, but you can try the full flow. Add Anthropic credits to use the live tutor.)"""


def mock_onboard_continue_message(topic: str) -> str:
    return f"""Thanks for that. I've built a short curriculum for **{topic}** to get you started.

Head to the Dashboard to see your plan, then start a Session to learn the first concept. Good luck!

(Demo mode: curriculum below is sample data.)"""


def mock_curriculum(topic: str) -> Curriculum:
    """Return a sample curriculum for demo mode."""
    t = topic.replace(" ", "_").lower()[:20]
    return Curriculum(
        modules=[
            Module(
                id=f"{t}-m1",
                title=f"Introduction to {topic}",
                order=1,
                concepts=[
                    Concept(id=f"{t}-c1", title=f"What is {topic}?", description="Core idea and context."),
                    Concept(id=f"{t}-c2", title="Key concepts", description="Main terms and building blocks."),
                ],
            ),
            Module(
                id=f"{t}-m2",
                title="Going deeper",
                order=2,
                concepts=[
                    Concept(id=f"{t}-c3", title="Practice and examples", description="Hands-on usage."),
                ],
            ),
        ],
        generated_at=datetime.utcnow().isoformat(),
    )


def mock_session_message(topic: str, concept_title: str) -> str:
    return f"""**{concept_title}**

This is a short intro to *{concept_title}* in the context of {topic}.

In a real session, the tutor would explain this concept in detail, with analogies and examples, then quiz you.

(Demo mode — add Anthropic API credits for the full experience.)"""


def mock_quiz():
    return {
        "questions": [
            {"id": "q1", "type": "mcq", "question": "What did we cover in this concept?", "options": ["Overview", "Advanced details only", "Nothing"], "correct_index": 0},
            {"id": "q2", "type": "open", "question": "In one sentence, what is the main idea?"},
        ]
    }


def mock_session_feedback() -> str:
    return "Nice work. In demo mode we don't score answers. Complete onboarding and add API credits to get real quizzes and adaptive feedback."
