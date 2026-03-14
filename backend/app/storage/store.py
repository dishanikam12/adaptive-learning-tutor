"""File-based store for user progress and curriculum (one JSON file per user)."""
import json
from pathlib import Path
from typing import Any

from .models import Curriculum, UserProgress

from app.config import DATA_DIR


def _path(user_id: str) -> Path:
    return DATA_DIR / f"user_{user_id}.json"


def get_store(user_id: str) -> "Store":
    return Store(user_id)


class Store:
    def __init__(self, user_id: str):
        self.user_id = user_id
        self._path = _path(user_id)

    def load(self) -> UserProgress:
        if not self._path.exists():
            return UserProgress(user_id=self.user_id)
        raw = json.loads(self._path.read_text())
        cur = raw.get("curriculum")
        if cur:
            raw["curriculum"] = Curriculum(**cur)
        return UserProgress(**raw)

    def save(self, progress: UserProgress) -> None:
        progress.user_id = self.user_id
        out = progress.model_dump(mode="json")
        if progress.curriculum:
            out["curriculum"] = progress.curriculum.model_dump(mode="json")
        self._path.write_text(json.dumps(out, indent=2))

    def update(self, **kwargs: Any) -> UserProgress:
        progress = self.load()
        for k, v in kwargs.items():
            if hasattr(progress, k):
                setattr(progress, k, v)
        self.save(progress)
        return progress
