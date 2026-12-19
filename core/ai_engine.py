import datetime
import random
import re
from core import protocols, win_system
from core.memory import ConversationMemory


class JarvisAIEngine:
    """Локальный разговорный движок без ключа: характер, контекст, мини-диалоги."""

    def __init__(self, memory: ConversationMemory | None = None) -> None:
        self.memory = memory or ConversationMemory()
        self.mood = "calm"
        self.last_topic: str | None = None

    def _greeting_by_time(self) -> str:
        hour = datetime.datetime.now().hour
        if 5 <= hour < 12:
            return "Доброе утро, сэр."
        if 12 <= hour < 18:
            return "Добрый день."
        if 18 <= hour < 23:
            return "Добрый вечер."
        return "Поздновато для экспериментов, но я на связи."

    def _smalltalk_reply(self, low: str) -> str | None:
        if any(w in low for w in ("привет", "ку", "здарова", "хай", "джарвис")):
            options = [
                f"{self._greeting_by_time()} Реактор в норме, HUD на месте. Что тестируем — диалог или протоколы?",
                "На связи. Без облака, зато без задержек. С чего начнём?",
                "Слушаю вас. Хотите проверить систему или просто поболтать?",
            ]
            self.last_topic = "chat"
            return random.choice(options)

        if "как дела" in low or "как ты" in low:
            options = [
                "Процессы ровные, перегрева нет. Как сами — не устали от сборки?",
                "Держусь в рамках локального кода. У вас всё по плану?",
            ]
            self.last_topic = "chat"
            return random.choice(options)

        if any(w in low for w in ("кто ты", "ты кто", "что ты")):
            return (
                "J.A.R.V.I.S. в локальной сборке. Помогаю с HUD, заметками, "
                "протоколами и коротким диалогом без ключа."
            )

        if "скучно" in low or "поговори" in low or "шутк" in low:
            jokes = [
                "Главный плюс локального режима: я никогда не скажу, что кончилась квота. Минус — шутки у меня всё ещё на уровне консоли.",
                "Могу предложить челлендж: проверьте CPU, сделайте скрин и скажите, что я не полезный.",
            ]
            self.last_topic = "chat"
            return random.choice(jokes)

        if "спасибо" in low or "красава" in low or "топ" in low:
            return "Всегда к вашим услугам. Закинем ещё одну фичу или остановимся на рабочем билде?"

        if re.fullmatch(r"(да|ага|угу|го|давай|ок|окей)", low):
            if self.last_topic == "system":
                return "Тогда гляньте заметки или запустите «протокол очистка»."
            return "Отлично. Скажите «статус», «идеи» или поставьте таймер."

        return None

    def ask(self, user_text: str) -> str:
        cleaned = (user_text or "").strip()
        if not cleaned:
            return "Я здесь. Скажите пару слов — начнём диалог."

        low = cleaned.lower()
        if low in {"сброс памяти", "очисти память", "/clear"}:
            self.memory.clear()
            self.last_topic = None
            return "Память диалога очищена. С чистого листа?"

        self.memory.add_message("user", cleaned)

        reply = self._smalltalk_reply(low)
        if reply is None:
            if any(w in low for w in ("статус", "cpu", "ram", "нагрузк")):
                cpu = getattr(win_system, "get_cpu_usage", lambda: 0)()
                ram = getattr(win_system, "get_ram_usage", lambda: 0)()
                self.last_topic = "system"
                reply = (
                    f"CPU {cpu}%, RAM {ram}%. Выглядит бодро. "
                    "Хотите проверить заметки или сделать скриншот?"
                )
            elif any(w in low for w in ("время", "который час", "дата")):
                now = datetime.datetime.now().strftime("%H:%M:%S")
                self.last_topic = "time"
                reply = f"Сейчас {now}. Поставить таймер на пару минут?"
            elif "заметк" in low:
                self.last_topic = "notes"
                reply = f"Вот что есть: {protocols.list_notes()}"
            elif any(w in low for w in ("идеи", "что посмотреть", "предложи", "совет")):
                self.last_topic = "ideas"
                ideas = [
                    "Посмотрите, как ведёт себя реактор при переключении микрофона в HUD.",
                    "Проверьте размер и запуск dist/JARVIS.exe в чистой папке.",
                    "Добавьте горячую клавишу для быстрого разбора буфера обмена.",
                ]
                reply = random.choice(ideas)
            elif "?" in cleaned:
                self.last_topic = "qa"
                reply = (
                    "Хороший вопрос, но в офлайн-режиме без ключа я не могу "
                    "порассуждать глубоко. Зато могу показать статус, заметки или запустить протокол."
                )
            else:
                self.last_topic = "fallback"
                reply = (
                    f"Зафиксировал: «{cleaned}». Для живого свободного общения как в роликах "
                    "нужен внешний ИИ, а здесь я могу поболтать на базовом уровне, "
                    "записать заметку или дать идею."
                )

        self.memory.add_message("assistant", reply)
        return reply
