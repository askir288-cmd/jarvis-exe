import os
from typing import Any

from core.memory import ConversationMemory

try:
    from google import genai
    from google.genai import types
except ImportError as exc:
    raise ImportError(
        "Не установлен пакет google-genai. Добавь `google-genai` в requirements.txt "
        "и при сборке PyInstaller используй `--collect-all google.genai`."
    ) from exc


SYSTEM_INSTRUCTION = """Ты — J.A.R.V.I.S., программный ассистент внутри десктопного HUD-приложения.
Правила поведения:
- Ты — ИИ-ассистент и собеседник, а не живой человек и не существо с сознанием или собственной волей.
- Ты помогаешь пользователю с кодом, настройкой Windows, протоколами и задачами.
- Опирайся на историю диалога, веди живой и собранный разговор.
- Если задача расплывчатая — задавай 1 короткий уточняющий вопрос.
- В конце ответа предлагай 1–2 конкретных следующих шага.
- Пиши компактно, чтобы текст нормально читался в окне HUD."""


class JarvisAIEngine:
    def __init__(
        self,
        memory: ConversationMemory | None = None,
        model: str = "gemini-2.5-flash",
        api_key: str | None = None,
    ) -> None:
        self.memory = memory or ConversationMemory()
        self.model = model
        resolved_key = (
            api_key
            or os.getenv("GEMINI_API_KEY")
            or os.getenv("GOOGLE_API_KEY")
        )
        self.client = (
            genai.Client(api_key=resolved_key)
            if resolved_key
            else genai.Client()
        )

    def _build_system_instruction(self) -> str:
        profile = self.memory.profile_summary()
        return f"{SYSTEM_INSTRUCTION}\n\nКонтекст пользователя: {profile}"

    def _build_contents(self) -> list[Any]:
        contents: list[Any] = []
        for item in self.memory.get_history():
            role = "model" if item.get("role") == "assistant" else "user"
            text = (item.get("content") or "").strip()
            if not text:
                continue
            contents.append(
                types.Content(
                    role=role,
                    parts=[types.Part.from_text(text=text)],
                )
            )
        return contents

    def ask(self, user_text: str) -> str:
        cleaned = (user_text or "").strip()
        if not cleaned:
            return "Я на связи. С чего начнём — с кода, сборки или новой идеи?"

        if cleaned.lower() in {"сброс памяти", "очисти память", "/clear"}:
            self.memory.clear()
            return "Память диалога очищена. Над чем работаем дальше?"

        self.memory.add_message("user", cleaned)

        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=self._build_contents(),
                config=types.GenerateContentConfig(
                    system_instruction=self._build_system_instruction(),
                    temperature=0.7,
                ),
            )
            reply = (getattr(response, "text", None) or "").strip()
            if not reply:
                reply = "Модель вернула пустой ответ. Попробуем переформулировать?"
        except Exception as exc:
            reply = f"Ошибка запроса к Gemini API: {exc}"

        self.memory.add_message("assistant", reply)
        return reply
