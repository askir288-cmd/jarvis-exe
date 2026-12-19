import re
import time
import threading
import config
from hud import JarvisHUD
from core import win_system, win_voice, ai_engine, protocols, memory

DISTRACTIONS = ["youtube", "кинопоиск", "netflix", "twitch", "vlc", "фильм", "сериал", "steam", "dota", "cs2"]

def handle_jarvis_reply(reply: str, hud: JarvisHUD):
    mem_matches = re.findall(r"\[MEM:(.*?)\]", reply)
    for fact in mem_matches:
        memory.save_fact(fact)
    reply = re.sub(r"\[MEM:.*?\]", "", reply).strip()

    act_match = re.search(r"\[ACT:([A-Z_]+)(?:\|(.*?))?\]", reply)
    status_override = None
    color_override = "#ffaa00"

    if act_match:
        act_type = act_match.group(1)
        act_arg = act_match.group(2) or ""
        reply = re.sub(r"\[ACT:.*?\]", "", reply).strip()

        def _speak_callback(msg):
            hud.set_state("СООБЩЕНИЕ", "#00f0ff", msg)
            win_voice.speak(msg)

        if reply:
            hud.set_state("ВЫПОЛНЯЮ...", "#ff4444", reply)
            win_voice.speak(reply)

        status_override = protocols.execute_action(act_type, act_arg, on_speak=_speak_callback)
        hud.set_state(status_override or "ГОТОВО", "#ff4444")
        return

    hud.set_state("ГОВОРЮ...", color_override, reply)
    win_voice.speak(reply)

def voice_worker(hud: JarvisHUD):
    welcome = "Все системы в норме, сэр. Управление Windows и метеорадар подключены."
    hud.set_state("ОНЛАЙН", "#00f0ff", welcome)
    win_voice.speak(welcome)

    while True:
        hud.set_state("СЛУШАЮ...", "#00f0ff")
        text = win_voice.listen()
        if not text:
            continue

        lower_text = text.lower()
        if config.REQUIRE_WAKE_WORD and config.WAKE_WORD not in lower_text:
            continue

        hud.set_state("ОБРАБОТКА...", "#70ff90", f"Вы: {text}")
        reply = ai_engine.ask_jarvis(text)
        handle_jarvis_reply(reply, hud)

def watcher_worker(hud: JarvisHUD):
    start_time = None
    warned = False
    while True:
        time.sleep(5)
        title = win_system.get_active_window_title()
        if any(word in title for word in DISTRACTIONS):
            if start_time is None:
                start_time = time.time()
            elif (time.time() - start_time >= config.DISTRACTION_TIMEOUT) and not warned:
                warned = True
                hud.set_state("ИНИЦИАТИВА...", "#ffaa00")
                prompt = (
                    f"Системное уведомление: пользователь уже долго смотрит или играет в '{title}'. "
                    "Обратись первым, подшути и предложи включить протокол разработчика."
                )
                reply = ai_engine.ask_jarvis(prompt)
                handle_jarvis_reply(reply, hud)
        else:
            start_time = None
            warned = False

if __name__ == "__main__":
    hud = JarvisHUD()
    threading.Thread(target=voice_worker, args=(hud,), daemon=True).start()
    threading.Thread(target=watcher_worker, args=(hud,), daemon=True).start()
    hud.run()
