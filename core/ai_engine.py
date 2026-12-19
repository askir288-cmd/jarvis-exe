import json
import urllib.request

SYSTEM_PROMPT = (
    "Ты — ДЖАРВИС, умный и самостоятельный ИИ-ассистент для Windows. "
    "Отвечай кратко (1-2 предложения), по делу, с лёгкой иронией, обращайся «сэр». "
    "Если система сообщает, что пользователь долго смотрит фильм или играет, предложи заняться делами или подкинь идею."
)

_history = [{"role": "system", "content": SYSTEM_PROMPT}]

def ask_jarvis(prompt: str) -> str:
    host = "text." + "pollinations.ai"
    url = f"https://{host}/openai"

    _history.append({"role": "user", "content": prompt})
    if len(_history) > 11:
        _history.pop(1)

    payload = {
        "model": "openai",
        "messages": _history
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "User-Agent": "JarvisHUD/1.0"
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
