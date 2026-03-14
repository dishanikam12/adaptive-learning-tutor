"""Claude tool definitions for the tutor agent."""


def get_tools_definitions() -> list[dict]:
    return [
        {
            "name": "get_user_progress",
            "description": "Get the current user's learning progress: curriculum (modules and concepts), completed modules/concepts, knowledge gaps, quiz history, and session stats. Call this at the start of a session to know what to teach next.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "The user's ID."},
                },
                "required": ["user_id"],
            },
        },
        {
            "name": "save_curriculum",
            "description": "Save the generated multi-week curriculum for the user. Call after onboarding (and optionally after diagnostics) with the full list of modules and concepts.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "string"},
                    "modules": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "id": {"type": "string"},
                                "title": {"type": "string"},
                                "order": {"type": "integer"},
                                "concepts": {
                                    "type": "array",
                                    "items": {
                                        "type": "object",
                                        "properties": {
                                            "id": {"type": "string"},
                                            "title": {"type": "string"},
                                            "description": {"type": "string"},
                                        },
                                        "required": ["id", "title"],
                                    },
                                },
                            },
                            "required": ["id", "title", "concepts"],
                        },
                    },
                },
                "required": ["user_id", "modules"],
            },
        },
        {
            "name": "save_progress",
            "description": "Update the user's progress: mark modules/concepts as completed, add or remove knowledge gaps. Call after a quiz or when you decide to revisit or skip material.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "string"},
                    "completed_module_ids": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of module IDs to mark complete (replaces existing if provided).",
                    },
                    "completed_concept_ids": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of concept IDs to mark complete.",
                    },
                    "knowledge_gaps": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Concepts or topics the user struggles with; used for revisits.",
                    },
                    "increment_session_count": {"type": "boolean", "default": False},
                    "add_time_minutes": {"type": "number", "description": "Minutes to add to total time spent."},
                },
                "required": ["user_id"],
            },
        },
        {
            "name": "save_quiz_result",
            "description": "Store the result of a quiz: questions, user answers, scores, and any weak concepts identified.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "string"},
                    "session_id": {"type": "string"},
                    "questions": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "id": {"type": "string"},
                                "type": {"type": "string"},
                                "question": {"type": "string"},
                                "options": {"type": "array", "items": {"type": "string"}},
                                "correct_index": {"type": "integer"},
                                "correct_answer": {"type": "string"},
                            },
                        },
                    },
                    "answers": {"type": "array", "items": {"type": "string"}},
                    "scores": {"type": "array", "items": {"type": "number"}},
                    "weak_concepts": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["user_id", "session_id", "questions", "answers", "scores"],
            },
        },
        {
            "name": "save_diagnostic_answers",
            "description": "Save the user's answers to onboarding diagnostic questions. Call after the user answers the diagnostic questions.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "string"},
                    "answers": {
                        "type": "object",
                        "additionalProperties": {"type": "string"},
                        "description": "Map of question_id to answer text.",
                    },
                },
                "required": ["user_id", "answers"],
            },
        },
        {
            "name": "search_web",
            "description": "Search the web for current learning resources: papers, videos, documentation, or exercises. Use to recommend up-to-date resources per module or concept.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query, e.g. 'Kubernetes beginner tutorial 2024' or 'reinforcement learning Q-learning paper'.",
                    },
                    "max_results": {"type": "integer", "description": "Max number of results to return.", "default": 5},
                },
                "required": ["query"],
            },
        },
    ]
