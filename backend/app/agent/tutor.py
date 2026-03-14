"""Run one or more tutor turns with Claude, including tool use."""
import json
import re
from typing import Any

from anthropic import Anthropic

from app.config import API_KEY
from app.tools import get_tools_definitions, run_tool
from .prompts import ONBOARDING_SYSTEM, SESSION_SYSTEM


def build_system_prompt(mode: str, topic: str = "", goal: str = "", level: str = "", hours_per_week: float = 0) -> str:
    if mode == "onboarding":
        return ONBOARDING_SYSTEM
    base = SESSION_SYSTEM
    if topic or goal or level or hours_per_week:
        base += f"\n\nCurrent user context: topic={topic}, goal={goal}, level={level}, hours_per_week={hours_per_week}."
    return base


def run_tutor_turn(
    mode: str,
    messages: list[dict[str, Any]],
    user_id: str,
    topic: str = "",
    goal: str = "",
    level: str = "",
    hours_per_week: float = 0,
) -> tuple[str, list[dict[str, Any]], dict[str, Any] | None]:
    """
    Run the tutor agent. Returns (assistant_text, updated_messages, quiz_json).
    quiz_json is extracted if the model outputs a QUIZ_JSON block.
    """
    client = Anthropic(api_key=API_KEY)
    system = build_system_prompt(mode, topic, goal, level, hours_per_week)
    tools = get_tools_definitions()
    current_messages = list(messages)
    quiz_json: dict[str, Any] | None = None
    max_iterations = 10
    iteration = 0

    while iteration < max_iterations:
        iteration += 1
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4096,
            system=system,
            messages=current_messages,
            tools=tools,
        )

        # Collect text and tool_use blocks
        text_parts = []
        tool_uses = []
        for block in response.content:
            if block.get("type") == "text":
                text_parts.append(block.get("text", ""))
            elif block.get("type") == "tool_use":
                tool_uses.append(block)

        full_text = "".join(text_parts)

        # Extract quiz if present
        quiz_match = re.search(r"QUIZ_JSON\s*(\{.*?\})\s*QUIZ_JSON", full_text, re.DOTALL)
        if quiz_match:
            try:
                quiz_json = json.loads(quiz_match.group(1))
            except json.JSONDecodeError:
                pass

        # Append assistant message (including tool_use) to history
        current_messages.append({"role": "assistant", "content": response.content})

        if not tool_uses:
            return full_text, current_messages, quiz_json

        # Build tool results and append as user message
        tool_results = []
        for tu in tool_uses:
            tid = tu.get("id") or ""
            name = tu.get("name") or ""
            inp = tu.get("input") or {}
            result = run_tool(name, inp, user_id=user_id)
            tool_results.append({"type": "tool_result", "tool_use_id": tid, "content": result})
        current_messages.append({"role": "user", "content": tool_results})

    return "I hit a loop; please try again.", current_messages, quiz_json
