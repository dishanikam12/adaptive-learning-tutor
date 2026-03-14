"""Execute agent tools and return results as JSON strings for Claude."""
import json
from datetime import datetime
from typing import Any

from app.config import API_KEY
from app.storage import get_store
from app.storage.models import Curriculum, Module, Concept, UserProgress


def run_tool(name: str, arguments: dict[str, Any], user_id: str | None = None) -> str:
    """Run a tool by name and return a JSON string result."""
    uid = arguments.get("user_id") or user_id
    if uid is None and name not in ("search_web",):
        return json.dumps({"error": "user_id required"})

    if name == "get_user_progress":
        return _get_user_progress(uid)
    if name == "save_curriculum":
        return _save_curriculum(uid, arguments)
    if name == "save_progress":
        return _save_progress(uid, arguments)
    if name == "save_quiz_result":
        return _save_quiz_result(uid, arguments)
    if name == "save_diagnostic_answers":
        return _save_diagnostic_answers(uid, arguments)
    if name == "search_web":
        return _search_web(arguments)
    return json.dumps({"error": f"Unknown tool: {name}"})


def _get_user_progress(user_id: str) -> str:
    store = get_store(user_id)
    progress = store.load()
    out = {
        "user_id": progress.user_id,
        "topic": progress.topic,
        "goal": progress.goal,
        "level": progress.level,
        "hours_per_week": progress.hours_per_week,
        "diagnostic_answers": progress.diagnostic_answers,
        "completed_module_ids": progress.completed_module_ids,
        "completed_concept_ids": progress.completed_concept_ids,
        "knowledge_gaps": progress.knowledge_gaps,
        "quiz_history": progress.quiz_history,
        "session_count": progress.session_count,
        "total_time_minutes": progress.total_time_minutes,
    }
    if progress.curriculum:
        out["curriculum"] = progress.curriculum.model_dump(mode="json")
    else:
        out["curriculum"] = None
    return json.dumps(out, indent=2)


def _save_curriculum(user_id: str, args: dict) -> str:
    store = get_store(user_id)
    progress = store.load()
    raw = args["modules"]
    modules = [
        Module(
            id=m["id"],
            title=m["title"],
            order=m.get("order", i),
            concepts=[Concept(id=c["id"], title=c["title"], description=c.get("description", "")) for c in m.get("concepts", [])],
        )
        for i, m in enumerate(raw)
    ]
    progress.curriculum = Curriculum(modules=modules, generated_at=datetime.utcnow().isoformat())
    store.save(progress)
    return json.dumps({"ok": True, "message": "Curriculum saved.", "modules_count": len(modules)})


def _save_progress(user_id: str, args: dict) -> str:
    store = get_store(user_id)
    progress = store.load()
    if "completed_module_ids" in args:
        progress.completed_module_ids = list(dict.fromkeys(args["completed_module_ids"]))
    if "completed_concept_ids" in args:
        progress.completed_concept_ids = list(dict.fromkeys(progress.completed_concept_ids + args["completed_concept_ids"]))
    if "knowledge_gaps" in args:
        progress.knowledge_gaps = list(dict.fromkeys(args["knowledge_gaps"]))
    if args.get("increment_session_count"):
        progress.session_count += 1
    if "add_time_minutes" in args:
        progress.total_time_minutes += args["add_time_minutes"]
    store.save(progress)
    return json.dumps({"ok": True, "message": "Progress saved."})


def _save_quiz_result(user_id: str, args: dict) -> str:
    store = get_store(user_id)
    progress = store.load()
    entry = {
        "session_id": args["session_id"],
        "questions": args.get("questions", []),
        "answers": args.get("answers", []),
        "scores": args.get("scores", []),
        "weak_concepts": args.get("weak_concepts", []),
    }
    progress.quiz_history.append(entry)
    if args.get("weak_concepts"):
        progress.knowledge_gaps = list(dict.fromkeys(progress.knowledge_gaps + args["weak_concepts"]))
    store.save(progress)
    return json.dumps({"ok": True, "message": "Quiz result saved."})


def _save_diagnostic_answers(user_id: str, args: dict) -> str:
    store = get_store(user_id)
    progress = store.load()
    progress.diagnostic_answers = dict(args.get("answers", {}))
    store.save(progress)
    return json.dumps({"ok": True, "message": "Diagnostic answers saved."})


def _search_web(args: dict) -> str:
    """Search the web via Tavily API for papers, videos, docs. Falls back to empty results if no key."""
    from app.config import TAVILY_API_KEY

    query = args.get("query", "").strip()
    max_results = min(int(args.get("max_results", 5)), 10)

    if not query:
        return json.dumps({"results": [], "query": "", "error": "Empty query"})

    if not TAVILY_API_KEY:
        return json.dumps({
            "results": [],
            "query": query,
            "error": "Web search not configured. Set TAVILY_API_KEY in .env (get a key at https://tavily.com).",
        })

    try:
        from tavily import TavilyClient
        client = TavilyClient(api_key=TAVILY_API_KEY)
        response = client.search(query=query, max_results=max_results, search_depth="basic")
        # Support both dict and object-style responses
        raw_list = response.get("results", []) if isinstance(response, dict) else getattr(response, "results", [])
        results = []
        for r in raw_list or []:
            if isinstance(r, dict):
                results.append({"title": r.get("title", ""), "url": r.get("url", ""), "snippet": r.get("content", "") or r.get("snippet", "")})
            else:
                results.append({"title": getattr(r, "title", ""), "url": getattr(r, "url", ""), "snippet": getattr(r, "content", "") or getattr(r, "snippet", "")})
        return json.dumps({"results": results, "query": query})
    except Exception as e:
        return json.dumps({"results": [], "query": query, "error": str(e)})
