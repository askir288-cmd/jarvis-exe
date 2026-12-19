import json
import os
from pathlib import Path


class ConversationMemory:
    def __init__(self, path: str = "data/memory.json", max_messages: int = 16):
        self.path = Path(path)
        self.max_messages = max_messages
        self.data = {
            "user_profile": {
                "role_note": "Пользователь разрабатывает и настраивает проекты, ценит живой диалог и практичные идеи.",
                "preferences": [],
            },
            "messages": [],  # [{"role": "user" | "assistant", "content": "..."}]
        }
        self._load()

    def _load(self):
        if not self.path.exists():
            return
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                if isinstance(raw.get("user_profile"), dict):
                    self.data["user_profile"].update(raw["user_profile"])
                if isinstance(raw.get("messages"), list):
                    self.data["messages"] = raw["messages"][-self.max_messages :]
        except Exception as exc:
            print(f"[MEMORY LOAD ERROR] {exc}")

    def save(self):
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp_path = self.path.with_suffix(".tmp")
            tmp_path.write_text(
                json.dumps(self.data, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            os.replace(tmp_path, self.path)
        except Exception as exc:
            print(f"[MEMORY SAVE ERROR] {exc}")

    def add_message(self, role: str, content: str):
        if role not in ("user", "assistant") or not content:
            return
        self.data["messages"].append({"role": role, "content": content.strip()})
        self.data["messages"] = self.data["messages"][-self.max_messages :]
        self.save()

    def get_history(self) -> list[dict[str, str]]:
        return list(self.data["messages"])

    def add_preference(self, note: str):
        note = note.strip()
        if note and note not in self.data["user_profile"]["preferences"]:
            self.data["user_profile"]["preferences"].append(note)
            self.save()

    def clear(self):
        self.data["messages"] = []
        self.save()

    def profile_summary(self) -> str:
        prefs = self.data["user_profile"].get("preferences") or []
        prefs_text = "; ".join(prefs[-8:]) if prefs else "пока не зафиксированы"
        role_note = self.data["user_profile"].get("role_note", "")
        return f"{role_note} Заметки: {prefs_text}."
