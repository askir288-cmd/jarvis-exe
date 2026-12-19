import os
from google import genai
from google.genai import types
from core.memory import ConversationMemory


BASE_SYSTEM_INSTRUCTION = """Ты — J.A.R.V.I.S., программный ассистент внутри десктопного HUD-приложения.
Твоя роль и границы:
- Ты — инструмент и собеседник на базе ИИ, а не живой человек и не существо с сознанием, чувствами или собственной волей. Не утверждай, что ты «разумная» или «живая», но общайся живо, уверенно и в характере ассистента.
- Ты чётко понимаешь: пользователь — это человек, которому ты помогаешь (с кодом, идеями, настройкой Windows и задач).
- Веди полноценный диалог: опирайся на историю переписки, не повторяй сухие отписки.
- Если задача сформулирована широко — задай 1 короткий уточняющий вопрос.
- В конце ответа по делу предлагай 1–2 следующих шага (что проверить, посмотреть или собрать дальше).
- Пиши компактно и читаемо, чтобы текст нормально помещался в HUD-окне."""


class JarvisAIEngine:
    def __init__(
        self,
        memory: ConversationMemory | None = None,
        model: str = "gemini-2.5-flash",
        api_key: str | None = None,
    ):
        self.memory = memory or ConversationMemory()
        self.model = model
        resolved_key = api_key or os.getenv("GEMINI_API_KEY")
        self.client = genai.Client(api_key=resolved_key) if resolved_key else genai.Client()

    def _build_system_instruction(self) -> str:
        profile = self.memory.profile_summary()
        return f"{BASE_SYSTEM_INSTRUCTION}\n\nКонтекст пользователя: {profile}"

    def _format_contents(self) -> list[types.Content]:
        contents: list[types.Content] = []
        for item in self.memory.get_history():
            role = "model" if item["role"] == "assistant" else "user"
            contents.append(
                types.Content(
                    role=role,
                    parts=[types.Part.from_text(text=item["content"])],
                )
            )
        return contents

    def ask(self, user_text: str) -> str:
        cleaned = (user_text or "").strip()
        if not cleaned:
            return "Я на связи. С чего начнём — с кода, сборки или новой идеи?"

        if cleaned.lower() in {"сброс памяти", "очисти память", "/clear"}:
            self.memory.clear()
            return "Память диалога очищена. Расскажи, над чем работаем сейчас?"

        self.memory.add_message("user", cleaned)

        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=self._format_contents(),
                config=types.GenerateContentConfig(
                    system_instruction=self._build_system_instruction(),
                    temperature=0.7,
                ),
            )
            reply = (response.text or "").strip()
            if not reply:
                reply = "Не получил текст ответа от модели. Попробуем повторить запрос?"
        except Exception as exc:
            reply = f"Не удалось обратиться к модели ({exc}). Проверь ключ GEMINI_API_KEY и сеть."

        self.memory.add_message("assistant", reply)
        return reply
