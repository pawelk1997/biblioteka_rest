
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional, Any


class Storage:
    """
    Tiny JSON-file storage for books. No SQL involved.
    Structure:
    {
        "next_id": 1,
        "books": [
            {"id": 1, "title": "...", "author": "...", "year": 2020, "read": false},
            ...
        ]
    }
    """
    def __init__(self, path: str = "data.json") -> None:
        self.path = Path(path)
        self._ensure_file()

    # --------------- public API ---------------
    def list_books(self) -> List[Dict[str, Any]]:
        return self._data()["books"]

    def get_book(self, book_id: int) -> Optional[Dict[str, Any]]:
        return next((b for b in self._data()["books"] if b["id"] == book_id), None)

    def create_book(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        data = self._data()
        new_id = data["next_id"]
        payload = {
            "id": new_id,
            "title": payload.get("title", "").strip(),
            "author": payload.get("author", "").strip(),
            "year": payload.get("year"),
            "read": bool(payload.get("read", False)),
        }
        data["books"].append(payload)
        data["next_id"] = new_id + 1
        self._save(data)
        return payload

    def update_book(self, book_id: int, payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        data = self._data()
        for idx, book in enumerate(data["books"]):
            if book["id"] == book_id:
                updated = {
                    "id": book_id,
                    "title": payload.get("title", book["title"]).strip(),
                    "author": payload.get("author", book["author"]).strip(),
                    "year": payload.get("year", book.get("year")),
                    "read": bool(payload.get("read", book.get("read", False))),
                }
                data["books"][idx] = updated
                self._save(data)
                return updated
        return None

    def delete_book(self, book_id: int) -> bool:
        data = self._data()
        before = len(data["books"])
        data["books"] = [b for b in data["books"] if b["id"] != book_id]
        after = len(data["books"])
        changed = before != after
        if changed:
            self._save(data)
        return changed

    # --------------- internal helpers ---------------
    def _ensure_file(self) -> None:
        if not self.path.exists():
            initial = {"next_id": 1, "books": []}
            self.path.write_text(json.dumps(initial, ensure_ascii=False, indent=2), encoding="utf-8")

    def _data(self) -> Dict[str, Any]:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _save(self, data: Dict[str, Any]) -> None:
        self.path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
