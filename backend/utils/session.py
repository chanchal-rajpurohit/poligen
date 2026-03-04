"""In-memory session store singleton."""
import os
from typing import Any, Optional


class SessionStore:
    def __init__(self) -> None:
        self._store: dict[str, dict[str, Any]] = {}

    def create(self, session_id: str, data: dict[str, Any]) -> None:
        self._store[session_id] = data

    def get(self, session_id: str) -> Optional[dict[str, Any]]:
        return self._store.get(session_id)

    def update(self, session_id: str, key: str, value: Any) -> None:
        if session_id in self._store:
            self._store[session_id][key] = value

    def delete(self, session_id: str) -> None:
        data = self._store.pop(session_id, {})
        for key in ("audio_path", "pdf_path"):
            path = data.get(key)
            if path and os.path.exists(path):
                try:
                    os.remove(path)
                except OSError:
                    pass


session_store = SessionStore()
