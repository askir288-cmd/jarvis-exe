import datetime
import random
from core.memory import ConversationMemory
from core import protocols, win_system


class JarvisAIEngine:
    """Локальный движок без API-ключа: диалог, заметки, статус и протоколы."""

    def __init__(self, memory: ConversationMemory | None = None) -> None:
        self.memory = memory or ConversationMemory()

    def ask(self, user_text: str) -> str:
        cleaned = (user_text or "").strip()
        if not cleaned:
            return "Я на связи (офлайн-режим, без ключа). Сказать протокол, статус или заметку?"

        low = cleaned.lower()
        if low in {"сброс памяти", "очисти память", "/clear"}:
            self.memory.clear()
            return "Память диалога очищена."

        self.memory.add_message("user", cleaned)

        if "статус" in low or "cpu" in low or "ram" in low:
            cpu = getattr(win_system, "get_cpu_usage", lambda: 0)()
            ram = getattr(win_system, "get_ram_usage", lambda: 0)()
            reply = f"Система: CPU {cpu}%, RAM {ram}%. Предлагаю проверить заметки или запустить очистку."
        elif "время" in low or "который час" in low:
            now = datetime.datetime.now().strftime("%H:%M:%S")
            reply = f"Текущее время: {now}. Нужен таймер?"
        elif "заметк" in low:
            reply = protocols.list_notes()
        elif "идеи" in low or "что посмотреть" in low or "предложи" in low:
            ideas = [
                "Проверь логи сборки PyInstaller и размер dist/JARVIS.exe.",
                "Потестируй протокол «очистка» и реакцию индикатора на микрофон.",
                "Добавь горячие клавиши для быстрого вызова буфера обмена.",
            ]
            reply = random.choice(ideas)
        else:
            reply = (
                f"Принял: «{cleaned}». В офлайн-режиме без ключа я работаю по локальным правилам. "
                "Уточни, что выполнить: протокол, скриншот, таймер или статус?"
            )

        self.memory.add_message("assistant", reply)
        return reply
