import re
import time
import threading
import config
from hud import JarvisHUD
from core import win_system, win_voice, ai_engine, protocols

DISTRACTIONS = ["youtube", "кинопоиск", "netflix", "twitch", "vlc", "фильм", "сериал", "steam", "dota", "cs2"]

def process_ai_response(reply: str, hud: JarvisHUD):
    match = re.search(r"\[PROTO:([A-Z]+)\]", reply)
    if match:
        proto_tag = match.group(1)
        status_text = protocols.execute_protocol(proto_tag)
        if status_text:
            hud.set_status(status_text)
        reply = re.sub(r"\[PROTO:[A-Z]+\]", "", reply).strip()
    else:
        hud.set_status("ГОВОРЮ...")

    win_voice.speak(reply)

def voice_worker(hud: JarvisHUD):
    win_voice.speak("Системы запущены, сэр. Все протоколы в режиме ожидания.")
    while True:
        hud.set_status("СЛУШАЮ...")
        text = win_voice.listen()
        if text:
            hud.set_status(f"ВЫ: {text}")
            reply = ai_engine.ask_jarvis(text)
            process_ai_response(reply, hud)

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
                hud.set_status("ИНИЦИАТИВА...")
                prompt = f"Системное уведомление: пользователь долго смотрит или играет в '{title}'. Обратись первым и предложи включить протокол разработчика."
                reply = ai_engine.ask_jarvis(prompt)
                process_ai_response(reply, hud)
        else:
            start_time = None
            warned = False

if __name__ == "__main__":
    hud = JarvisHUD()
    threading.Thread(target=voice_worker, args=(hud,), daemon=True).start()
    threading.Thread(target=watcher_worker, args=(hud,), daemon=True).start()
    hud.run()
