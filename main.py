import re
import threading
from core.ai_engine import JarvisAIEngine
from core.memory import ConversationMemory
from core.monitor import JarvisMonitor
from core import protocols
from hud import JarvisHUD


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
        return ai.ask(f"Проанализируй содержимое буфера обмена пользователя:\n{clip}")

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

    monitor = JarvisMonitor(hud=hud, memory=memory)
    briefing = monitor.startup_briefing()
    hud.set_state("ONLINE", "#00f0ff", briefing)
    monitor.start()

    def handle_user_input(user_text: str):
        def _worker():
            hud.set_state("THINKING", "#70ff90", "Анализирую запрос...")
            reply = route_command(user_text, ai, hud, monitor)
            hud.set_state("ONLINE", "#00f0ff", reply)

        threading.Thread(target=_worker, daemon=True).start()

    # Пример: если в hud.py добавишь поле ввода entry и кнопку/Enter:
    # entry.bind("<Return>", lambda e: (handle_user_input(entry.get()), entry.delete(0, "end")))
    hud.submit_callback = handle_user_input

    try:
        hud.run()
    finally:
        monitor.stop()


if __name__ == "__main__":
    main()
