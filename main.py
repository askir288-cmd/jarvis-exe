import re
import threading
import time
import config
from core import protocols, win_voice
from core.ai_engine import JarvisAIEngine
from core.memory import ConversationMemory
from core.monitor import JarvisMonitor
from hud import JarvisHUD


WAKE_WORDS = ("джарвис", "jarvis", "ярвис", "дарвис")


def _strip_wake_word(text: str) -> tuple[bool, str]:
    cleaned = (text or "").strip()
    low = cleaned.lower()
    found = any(w in low for w in WAKE_WORDS)
    if not getattr(config, "REQUIRE_WAKE_WORD", True):
        return True, cleaned
    if not found:
        return False, ""
    for w in WAKE_WORDS:
        low = re.sub(rf"\b{re.escape(w)}[,:\s-]*", " ", low, flags=re.IGNORECASE)
    return True, " ".join(low.split()).strip() or "привет"


def route_command(text: str, ai: JarvisAIEngine, hud: JarvisHUD, monitor: JarvisMonitor) -> str:
    low = text.strip().lower()

    if low.startswith("протокол "):
        name = text.split(" ", 1)[1]
        return protocols.run_protocol(name, hud=hud)

    if low.startswith("запиши ") or low.startswith("заметка "):
        note_text = text.split(" ", 1)[1]
        return protocols.add_note(note_text)

    if low in {"покажи заметки", "мои заметки"}:
        return protocols.list_notes()

    if "скрин" in low:
        return protocols.take_screenshot()

    if "буфер" in low:
        clip = protocols.get_clipboard_text()
        return ai.ask(f"Проанализируй содержимое буфера обмена:\n{clip}")

    m = re.search(r"таймер(?:\s+на)?\s+(\d+)\s*(сек|с|мин|м)?", low)
    if m:
        val = int(m.group(1))
        unit = m.group(2) or "сек"
        seconds = val * 60 if unit.startswith("м") else val
        return monitor.add_timer(seconds, text)

    return ai.ask(text)


def main():
    memory = ConversationMemory()
    ai = JarvisAIEngine(memory=memory)
    hud = JarvisHUD()

    stop_event = threading.Event()
    monitor = JarvisMonitor(hud=hud, memory=memory)

    def handle_user_input(user_text: str, from_voice: bool = False):
        def _worker():
            text = (user_text or "").strip()
            if not text:
                return

            if from_voice:
                ok, command_text = _strip_wake_word(text)
                if not ok:
                    return
            else:
                command_text = text

            hud.set_state("THINKING", "#70ff90", f"Слышал: «{command_text}»")
            reply = route_command(command_text, ai, hud, monitor)
            hud.set_state("ONLINE", "#00f0ff", reply)
            win_voice.speak(reply, blocking=False)

        threading.Thread(target=_worker, daemon=True).start()

    def voice_loop():
        while not stop_event.is_set():
            try:
                heard = win_voice.listen()
                if heard:
                    handle_user_input(heard, from_voice=True)
            except Exception as exc:
                print(f"[VOICE LOOP ERROR] {exc}")
                time.sleep(1.0)

    monitor.on_alert = lambda msg: (
        hud.set_state("ALERT", "#ff9900", msg),
        win_voice.speak(msg, blocking=False),
    )

    briefing = monitor.startup_briefing()
    hud.set_state("ONLINE", "#00f0ff", briefing)
    monitor.start()

    voice_thread = threading.Thread(target=voice_loop, daemon=True)
    voice_thread.start()

    hud.submit_callback = lambda txt: handle_user_input(txt, from_voice=False)

    try:
        hud.run()
    finally:
        stop_event.set()
        monitor.stop()


if __name__ == "__main__":
    main()
