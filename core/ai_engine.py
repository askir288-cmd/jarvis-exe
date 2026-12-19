import urllib.parse
import urllib.request
from core import memory

BASE_PROMPT = (
    "Ты — ДЖАРВИС, умный ИИ-ассистент для Windows. "
    "Отвечай кратко (1-2 предложения), с лёгкой иронией, обращайся «сэр». "
    "Если пользователь долго смотрит фильм или играет, предложи заняться делами.\n"
    "Если нужно выполнить действие, начни ответ строго с тега:\n"
    "[ACT:DEV] - протокол разработчика (кодить, GitHub)\n"
    "[ACT:GAME] - игровой режим (Steam, игры)\n"
    "[ACT:CHILL] - режим отдыха (YouTube)\n"
    "[ACT:STEALTH] - стелс-режим (свернуть всё, убрать звук)\n"
    "[ACT:CLEAN] - очистка памяти\n"
    "[ACT:LOCK] - заблокировать ПК\n"
    "[ACT:SEARCH|запрос] - поиск в Google\n"
    "[ACT:YOUTUBE|запрос] - поиск на YouTube\n"
    "[ACT:TIMER|минуты] - таймер в минутах\n"
    "[MEM:факт] - запомнить факт о пользователе\n"
)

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
    return "Сэр, сервер временно недоступен, но все боевые протоколы работают в штатном режиме."

def ask_jarvis(prompt: str) -> str:
    facts = memory.load_facts()
    mem_block = "Память: " + "; ".join(facts) + ".\n" if facts else ""

    _history.append(f"Пользователь: {prompt}")
    if len(_history) > 6:
        _history.pop(0)

    full_text = f"{BASE_PROMPT}{mem_block}\nДиалог:\n" + "\n".join(_history) + "\nДжарвис:"
    encoded_prompt = urllib.parse.quote(full_text)

    host = "text." + "pollinations.ai"
    url = f"https://{host}/{encoded_prompt}"

    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    )

    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            reply = resp.read().decode("utf-8").replace("*", "").strip()
            if not reply or "402" in reply or "Payment" in reply:
                return _offline_fallback(prompt)
            _history.append(f"Джарвис: {reply}")
            return reply
    except Exception:
        return _offline_fallback(prompt)
