import datetime
import threading
import time
from core import protocols, win_system, win_voice


class JarvisMonitor:
    def __init__(self, hud, memory=None, on_alert=None):
        self.hud = hud
        self.memory = memory
        self.on_alert = on_alert
        self._stop_event = threading.Event()
        self._high_load_ticks = 0
        self._timers: list[tuple[float, str]] = []
        self._lock = threading.Lock()

    def add_timer(self, seconds: int, label: str) -> str:
        fire_at = time.monotonic() + max(1, seconds)
        with self._lock:
            self._timers.append((fire_at, label))
        return f"Таймер «{label}» поставлен на {seconds} сек."

    def startup_briefing(self) -> str:
        now = datetime.datetime.now().strftime("%H:%M")
        cpu = self._safe_cpu()
        ram = self._safe_ram()
        notes = protocols.list_notes()
        return f"Брифинг {now}: CPU {cpu}%, RAM {ram}%. Заметки: {notes}"

    def _safe_cpu(self) -> float:
        fn = getattr(win_system, "get_cpu_usage", None)
        if callable(fn):
            try:
                return float(fn())
            except Exception:
                return 0.0
        return 0.0

    def _safe_ram(self) -> float:
        fn = getattr(win_system, "get_ram_usage", None)
        if callable(fn):
            try:
                return float(fn())
            except Exception:
                return 0.0
        return 0.0

    def _safe_audio_level(self) -> float:
        for name in ("get_audio_level", "get_mic_level", "read_rms"):
            fn = getattr(win_voice, name, None)
            if callable(fn):
                try:
                    return float(fn())
                except Exception:
                    return 0.0
        return 0.0

    def start(self):
        threading.Thread(target=self._loop, daemon=True).start()

    def stop(self):
        self._stop_event.set()

    def _loop(self):
        while not self._stop_event.is_set():
            # 1. Реакция реактора на звук (если в win_voice есть измеритель уровня)
            level = self._safe_audio_level()
            if level > 0:
                self.hud.set_audio_level(level)

            # 2. Проверка таймеров
            now_m = time.monotonic()
            due = []
            with self._lock:
                remaining = []
                for fire_at, label in self._timers:
                    if fire_at <= now_m:
                        due.append(label)
                    else:
                        remaining.append((fire_at, label))
                self._timers = remaining

            for label in due:
                msg = f"Напоминание: {label}"
                self.hud.set_state("ТАЙМЕР", "#ffd000", msg)
                if callable(self.on_alert):
                    self.on_alert(msg)

            # 3. Анти-спам мониторинг CPU / RAM (> 90% ~15 сек)
            cpu = self._safe_cpu()
            ram = self._safe_ram()
            if cpu >= 90 or ram >= 90:
                self._high_load_ticks += 1
            else:
                self._high_load_ticks = 0

            if self._high_load_ticks >= 5:
                self._high_load_ticks = 0
                alert = f"Высокая нагрузка: CPU {cpu:.0f}%, RAM {ram:.0f}%. Закрыть лишнее?"
                self.hud.set_state("OVERLOAD", "#ff4d4d", alert)
                if callable(self.on_alert):
                    self.on_alert(alert)

            time.sleep(3)
