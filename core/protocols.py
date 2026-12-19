import datetime
import json
import os
import subprocess
from pathlib import Path

NOTES_PATH = Path("data/notes.json")


def _load_notes() -> list[dict]:
    if not NOTES_PATH.exists():
        return []
    try:
        data = json.loads(NOTES_PATH.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _save_notes(notes: list[dict]) -> None:
    NOTES_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp = NOTES_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(notes, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, NOTES_PATH)


def add_note(text: str) -> str:
    text = text.strip()
    if not text:
        return "Нечего записывать, сэр."
    notes = _load_notes()
    notes.append({
        "time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "text": text,
    })
    _save_notes(notes)
    return f"Записал: «{text}»."


def list_notes() -> str:
    notes = _load_notes()
    if not notes:
        return "Заметок пока нет."
    tail = notes[-5:]
    return " / ".join(f"[{n['time']}] {n['text']}" for n in tail)


def take_screenshot() -> str:
    out_dir = Path("data/screenshots")
    out_dir.mkdir(parents=True, exist_ok=True)
    filename = out_dir / f"shot_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    try:
        from PIL import ImageGrab
        img = ImageGrab.grab()
        img.save(filename)
        return f"Скриншот сохранён: {filename}"
    except Exception as exc:
        return f"Не удалось сделать скриншот ({exc}). Убедись, что установлен Pillow."


def get_clipboard_text() -> str:
    try:
        cmd = ["powershell", "-NoProfile", "-Command", "Get-Clipboard -Raw"]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=4)
        text = (res.stdout or "").strip()
        return text[:1500] if text else "Буфер обмена пуст."
    except Exception as exc:
        return f"Ошибка чтения буфера: {exc}"


def set_mute(mute: bool) -> str:
    # Виртуальная клавиша VK_VOLUME_MUTE через PowerShell / nircmd-альтернативу
    script = (
        "$wsh = New-Object -ComObject WScript.Shell; "
        "$wsh.SendKeys([char]173)"
    )
    try:
        subprocess.run(["powershell", "-NoProfile", "-Command", script], timeout=4, check=False)
        return "Звук приглушён / переключён." if mute else "Состояние звука переключено."
    except Exception as exc:
        return f"Не удалось изменить звук: {exc}"


def run_protocol(name: str, hud=None) -> str:
    key = (name or "").strip().lower()

    if key in {"работа", "код", "work"}:
        if hud:
            hud.set_state("ПРОТОКОЛ: КОД", "#00f0ff", "Запускаю рабочее окружение.")
        return "Протокол «Работа» активирован: проверь открытые IDE и вкладки."

    if key in {"игра", "game"}:
        try:
            subprocess.run(["powercfg", "/setactive", "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c"], timeout=4, check=False)
        except Exception:
            pass
        if hud:
            hud.set_state("COMBAT / GAME", "#ff9900", "Режим максимальной производительности.")
        return "Протокол «Игра»: запрошен профиль высокой производительности."

    if key in {"очистка", "clean"}:
        temp_dir = Path(os.environ.get("TEMP", ""))
        removed = 0
        if temp_dir.exists():
            for item in temp_dir.iterdir():
                try:
                    if item.is_file():
                        item.unlink()
                        removed += 1
                except Exception:
                    continue
        return f"Протокол «Очистка»: удалено временных файлов — {removed}."

    if key in {"тишина", "silent"}:
        msg = set_mute(True)
        if hud:
            hud.set_state("STEALTH", "#6aa6ff", "Режим тишины активен.")
        return f"Протокол «Тишина»: {msg}"

    return f"Неизвестный протокол «{name}». Доступны: работа, игра, очистка, тишина."
