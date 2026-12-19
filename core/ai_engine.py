import json
import urllib.request
from core import memory

BASE_PROMPT = (
    "Ты — ДЖАРВИС, продвинутый персональный ИИ-ассистент для Windows. "
    "Отвечай кратко (1-2 предложения), по делу, с лёгкой иронией, обращайся «сэр». "
    "Если система сообщает, что пользователь долго смотрит фильм или играет, предложи заняться делами.\n\n"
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

_history = []

def ask_jarvis(prompt: str) -> str:
    host = "text." + "pollinations.ai"
    url = f"https://{host}/openai"

    facts = memory.load_facts()
    mem_block = "\nЧТО ТЫ ПОМНИШЬ О ПОЛЬЗОВАТЕЛЕ:\n" + "\n".join(f"- {f}" for f in facts) if facts else ""
    full_system = BASE_PROMPT + mem_block

    _history.append({"role": "user", "content": prompt})
    if len(_history) > 10:
        _history.pop(0)

    messages = [{"role": "system", "content": full_system}] + _history

    payload = {
        "model": "openai",
        "messages": messages
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "User-Agent": "JarvisHUD/2.0"
        }
    )

    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            reply = data["choices"][0]["message"]["content"].replace("*", "").strip()
            _history.append({"role": "assistant", "content": reply})
            return reply
    except Exception as e:
        return f"Сэр, возникла заминка со связью: {e}"
