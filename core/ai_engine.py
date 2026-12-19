from g4f.client import Client
from core import memory

BASE_PROMPT = (
    "Ты — ДЖАРВИС, продвинутый персональный ИИ-ассистент для Windows. "
    "Отвечай кратко (1-2 предложения), по делу, с лёгкой иронией, обращайся «сэр». "
    "Если пользователь долго смотрит фильм или играет, предложи заняться делами.\n\n"
    "У тебя полный доступ к Windows. Если нужно выполнить действие, начни ответ строго с нужного тега:\n"
    "- [ACT:DEV] — протокол разработчика (кодить, GitHub, работа).\n"
    "- [ACT:GAME] — игровой режим (Steam, поиграть).\n"
    "- [ACT:CHILL] — режим отдыха (YouTube).\n"
    "- [ACT:STEALTH] — стелс-режим (свернуть все окна и убрать звук).\n"
    "- [ACT:CLEAN] — очистка памяти от лишних процессов.\n"
    "- [ACT:MIN_ACTIVE] — свернуть текущее окно (или убрать в трей).\n"
    "- [ACT:MAX_ACTIVE] — развернуть текущее окно на весь экран.\n"
    "- [ACT:CLOSE_ACTIVE] — закрыть текущее активное окно.\n"
    "- [ACT:SWITCH_WIN] — переключить окно (Alt+Tab).\n"
    "- [ACT:VOL_UP] — сделать громче.\n"
    "- [ACT:VOL_DOWN] — сделать тише.\n"
    "- [ACT:MUTE] — выключить или включить звук.\n"
    "- [ACT:SCREENSHOT] — сделать скриншот экрана.\n"
    "- [ACT:TASKMGR] — открыть диспетчер задач.\n"
    "- [ACT:EXPLORER] — открыть проводник (мой компьютер).\n"
    "- [ACT:SETTINGS] — открыть параметры Windows.\n"
    "- [ACT:LOCK] — заблокировать компьютер.\n"
    "- [ACT:SLEEP] — перевести ПК в спящий режим.\n"
    "- [ACT:SHUTDOWN] — выключить компьютер.\n"
    "- [ACT:RESTART] — перезагрузить компьютер.\n"
    "- [ACT:CANCEL_OFF] — отменить выключение или перезагрузку.\n"
    "- [ACT:WEATHER|город] — узнать погоду на сегодня (если город не назван, оставь пустым: [ACT:WEATHER|]).\n"
    "- [ACT:SEARCH|запрос] — найти в Google.\n"
    "- [ACT:YOUTUBE|запрос] — найти видео на YouTube.\n"
    "- [ACT:TIMER|минуты] — поставить таймер.\n"
    "- [MEM:факт] — запомнить важную информацию о пользователе навсегда.\n"
)

_client = Client()
_history = []

def _offline_fallback(prompt: str) -> str:
    p = prompt.lower()
    if "погод" in p:
        return "[ACT:WEATHER|] Запрашиваю метеосводку, сэр."
    if any(w in p for w in ["сверни окно", "в трей", "свернуть окно"]):
        return "[ACT:MIN_ACTIVE] Сворачиваю окно, сэр."
    if any(w in p for w in ["разверни", "на весь экран"]):
        return "[ACT:MAX_ACTIVE] Разворачиваю окно, сэр."
    if any(w in p for w in ["закрой окно", "закрыть окно"]):
        return "[ACT:CLOSE_ACTIVE] Закрываю активное окно, сэр."
    if any(w in p for w in ["переключи окно", "следующее окно"]):
        return "[ACT:SWITCH_WIN] Переключаю, сэр."
    if "скриншот" in p:
        return "[ACT:SCREENSHOT] Активирую захват экрана, сэр."
    if "диспетчер" in p:
        return "[ACT:TASKMGR] Открываю диспетчер задач, сэр."
    if "проводник" in p:
        return "[ACT:EXPLORER] Открываю проводник, сэр."
    if "громче" in p:
        return "[ACT:VOL_UP] Прибавляю громкость, сэр."
    if "тише" in p:
        return "[ACT:VOL_DOWN] Убавляю громкость, сэр."
    if any(w in p for w in ["без звука", "выключи звук", "включи звук"]):
        return "[ACT:MUTE] Переключаю звук, сэр."
    if "спящий" in p:
        return "[ACT:SLEEP] Перевожу систему в спящий режим, сэр."
    if "отмени выключение" in p:
        return "[ACT:CANCEL_OFF] Выключение отменено, сэр."
    if "выключи компьютер" in p:
        return "[ACT:SHUTDOWN] Инициирую выключение через 30 секунд, сэр."
    if "перезагрузи" in p:
        return "[ACT:RESTART] Перезагрузка через 30 секунд, сэр."
    if any(w in p for w in ["разработчик", "кодить", "гитхаб", "github"]):
        return "[ACT:DEV] Протокол разработчик активирован, сэр."
    if any(w in p for w in ["игров", "стим", "steam", "играть"]):
        return "[ACT:GAME] Игровой режим запущен, сэр."
    if any(w in p for w in ["отдых", "чилл", "ютуб", "youtube"]):
        return "[ACT:CHILL] Перехожу в режим отдыха, сэр."
    if any(w in p for w in ["стелс", "сверни всё", "прячь"]):
        return "[ACT:STEALTH] Стелс-режим активирован, сэр."
    if "заблокируй" in p:
        return "[ACT:LOCK] Блокирую рабочую станцию, сэр."
    return "Сэр, внешние каналы связи сейчас перегружены, но все команды Windows работают в штатном режиме."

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
