from g4f.client import Client
from core import memory

BASE_PROMPT = (
    "Ты — ДЖАРВИС, продвинутый персональный ИИ-ассистент для Windows. "
    "Отвечай кратко (1-2 предложения), по делу, с лёгкой иронией, обращайся «сэр». "
    "Если пользователь долго смотрит фильм или играет, предложи заняться делами.\n\n"
    "У тебя есть команды и протоколы. Если нужно выполнить действие, начни ответ строго с нужного тега:\n"
    "- [ACT:DEV] — протокол разработчика (кодить, GitHub, работа).\n"
    "- [ACT:GAME] — игровой режим (открыть Steam, поиграть).\n"
    "- [ACT:CHILL] — режим отдыха (YouTube, расслабиться).\n"
    "- [ACT:STEALTH] — стелс-режим (всё свернуть, выключить звук).\n"
    "- [ACT:CLEAN] — очистка памяти от лишних процессов.\n"
    "- [ACT:LOCK] — заблокировать экран компьютера.\n"
    "- [ACT:SEARCH|запрос] — найти что-то в Google.\n"
    "- [ACT:YOUTUBE|запрос] — найти видео на YouTube.\n"
    "- [ACT:TIMER|минуты] — поставить таймер в минутах.\n"
    "- [MEM:факт] — запомнить важную информацию о пользователе навсегда.\n"
)

_client = Client()
_history = []

def _offline_fallback(prompt: str) -> str:
    p = prompt.lower()
    if any(w in p for w in ["разработчик", "кодить", "гитхаб", "github", "работ"]):
        return "[ACT:DEV] Протокол разработчик активирован, сэр."
    if any(w in p for w in ["игров", "стим", "steam", "играть", "катку"]):
        return "[ACT:GAME] Игровой режим запущен, сэр. Открываю Steam."
    if any(w in p for w in ["отдых", "чилл", "ютуб", "youtube", "кино"]):
        return "[ACT:CHILL] Перехожу в режим отдыха, сэр."
    if any(w in p for w in ["стелс", "тихо", "сверни", "прячь", "тревога"]):
        return "[ACT:STEALTH] Стелс-режим активирован, сэр."
    if any(w in p for w in ["очист", "тормоз", "память"]):
        return "[ACT:CLEAN] Выполняю оптимизацию системы, сэр."
    if any(w in p for w in ["заблокируй", "блок"]):
        return "[ACT:LOCK] Блокирую рабочую станцию, сэр."
    return "Сэр, внешние каналы связи сейчас перегружены, но все боевые протоколы работают в штатном режиме."

def ask_jarvis(prompt: str) -> str:
    facts = memory.load_facts()
    mem_block = "\nЧТО ТЫ ПОМНИШЬ О ПОЛЬЗОВАТЕЛЕ:\n" + "\n".join(f"- {f}" for f in facts) if facts else ""
    full_system = BASE_PROMPT + mem_block

    _history.append({"role": "user", "content": prompt})
    if len(_history) > 8:
        _history.pop(0)

    messages = [{"role": "system", "content": full_system}] + _history

    try:
        response = _client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            web_search=False
        )
        reply = response.choices[0].message.content.replace("*", "").strip()
        if not reply:
            return _offline_fallback(prompt)
        _history.append({"role": "assistant", "content": reply})
        return reply
    except Exception:
        return _offline_fallback(prompt)
