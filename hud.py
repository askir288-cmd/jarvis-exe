import datetime
import math
import os
import queue
import tkinter as tk
from tkinter import ttk
import config
from core import win_system, win_voice

# Полноценная объёмная 3D-модель костюма Mark VII (вершины: x, y, z)
SUIT_VERTS = [
    # 0-7: Шлем
    (0.0, -1.78, 0.05),    # 0: макушка
    (-0.20, -1.62, 0.18),  # 1: лоб лев
    (0.20, -1.62, 0.18),   # 2: лоб прав
    (-0.22, -1.42, 0.22),  # 3: скула лев
    (0.22, -1.42, 0.22),   # 4: скула прав
    (-0.14, -1.24, 0.24),  # 5: челюсть лев
    (0.14, -1.24, 0.24),   # 6: челюсть прав
    (0.0, -1.52, -0.22),   # 7: затылок

    # 8-13: Массивные наплечники и спина
    (-0.58, -1.12, 0.14),  # 8: наплечник лев перед
    (0.58, -1.12, 0.14),   # 9: наплечник прав перед
    (-0.54, -1.12, -0.20), # 10: наплечник лев зад
    (0.54, -1.12, -0.20),  # 11: наплечник прав зад
    (-0.22, -1.16, 0.12),  # 12: ключица лев
    (0.22, -1.16, 0.12),   # 13: ключица прав

    # 14-21: Грудные пластины и пресс
    (-0.46, -0.65, 0.28),  # 14: грудь лев край
    (0.46, -0.65, 0.28),   # 15: грудь прав край
    (0.0, -0.72, 0.34),    # 16: центр груди (РЕАКТОР)
    (-0.32, -0.18, 0.22),  # 17: пресс лев
    (0.32, -0.18, 0.22),   # 18: пресс прав
    (-0.30, -0.18, -0.20), # 19: спина низ лев
    (0.30, -0.18, -0.20),  # 20: спина низ прав
    (0.0, -0.75, -0.26),   # 21: центр спины

    # 22-25: Броня таза
    (-0.36, 0.12, 0.20),   # 22: бедро лев
    (0.36, 0.12, 0.20),    # 23: бедро прав
    (0.0, 0.18, 0.24),     # 24: пах/пояс центр
    (0.0, 0.14, -0.20),    # 25: таз зад

    # 26-31: Левая рука (бицепс, предплечье, кулак)
    (-0.74, -0.60, 0.05),  # 26: локоть лев внеш
    (-0.52, -0.60, 0.08),  # 27: локоть лев внутр
    (-0.84, -0.05, 0.16),  # 28: запястье лев внеш
    (-0.66, -0.05, 0.18),  # 29: запястье лев внутр
    (-0.80, 0.16, 0.20),   # 30: кулак лев

    # 32-36: Правая рука
    (0.74, -0.60, 0.05),   # 32: локоть прав внеш
    (0.52, -0.60, 0.08),   # 33: локоть прав внутр
    (0.84, -0.05, 0.16),   # 34: запястье прав внеш
    (0.66, -0.05, 0.18),   # 35: запястье прав внутр
    (0.80, 0.16, 0.20),    # 36: кулак прав

    # 37-42: Левая нога (бедро, голень, сапог)
    (-0.42, 0.85, 0.18),   # 37: колено лев внеш
    (-0.16, 0.85, 0.18),   # 38: колено лев внутр
    (-0.44, 1.56, 0.04),   # 39: щиколотка лев внеш
    (-0.20, 1.56, 0.04),   # 40: щиколотка лев внутр
    (-0.46, 1.75, 0.28),   # 41: носок лев внеш
    (-0.20, 1.75, 0.28),   # 42: носок лев внутр

    # 43-48: Правая нога
    (0.42, 0.85, 0.18),    # 43: колено прав внеш
    (0.16, 0.85, 0.18),    # 44: колено прав внутр
    (0.44, 1.56, 0.04),    # 45: щиколотка прав внеш
    (0.20, 1.56, 0.04),    # 46: щиколотка прав внутр
    (0.46, 1.75, 0.28),    # 47: носок прав внеш
    (0.20, 1.75, 0.28),    # 48: носок прав внутр

    # 49-52: Глаза шлема
    (-0.15, -1.48, 0.23),  # 49: левый глаз внеш
    (-0.04, -1.46, 0.26),  # 50: левый глаз внутр
    (0.04, -1.46, 0.26),   # 51: правый глаз внутр
    (0.15, -1.48, 0.23),   # 52: правый глаз внеш
]

# Полигоны пластин брони: (список_вершин, цвет_заливки, цвет_контура)
RED_DARK = "#7a1218"
RED_MID = "#b31b24"
GOLD = "#d4a22a"

SUIT_FACES = [
    # Шлем (красный купол + золотая лицевая маска)
    ([0, 1, 2], RED_MID, "#ff4d4d"),
    ([0, 1, 7], RED_DARK, "#aa2222"),
    ([0, 2, 7], RED_DARK, "#aa2222"),
    ([1, 3, 5, 6, 4, 2], GOLD, "#ffe066"),
    ([3, 5, 7], RED_DARK, "#aa2222"),
    ([4, 6, 7], RED_DARK, "#aa2222"),

    # Грудь и наплечники
    ([8, 12, 16, 14], RED_MID, "#ff4d4d"),
    ([9, 13, 16, 15], RED_MID, "#ff4d4d"),
    ([8, 10, 14], RED_DARK, "#ff4d4d"),
    ([9, 11, 15], RED_DARK, "#ff4d4d"),
    ([10, 11, 21], RED_DARK, "#aa2222"),
    ([10, 19, 21], RED_DARK, "#aa2222"),
    ([11, 20, 21], RED_DARK, "#aa2222"),

    # Пресс
    ([14, 16, 17], GOLD, "#ffe066"),
    ([15, 16, 18], GOLD, "#ffe066"),
    ([16, 17, 24, 18], RED_MID, "#ff4d4d"),
    ([19, 20, 25], RED_DARK, "#aa2222"),

    # Пояс и таз
    ([17, 22, 24], RED_DARK, "#ff4d4d"),
    ([18, 23, 24], RED_DARK, "#ff4d4d"),
    ([22, 23, 25], RED_DARK, "#aa2222"),

    # Левая рука
    ([8, 14, 27, 26], GOLD, "#ffe066"),
    ([26, 27, 29, 28], RED_MID, "#ff4d4d"),
    ([28, 29, 30], RED_DARK, "#ff4d4d"),

    # Правая рука
    ([9, 15, 33, 32], GOLD, "#ffe066"),
    ([32, 33, 35, 34], RED_MID, "#ff4d4d"),
    ([34, 35, 36], RED_DARK, "#ff4d4d"),

    # Левая нога
    ([22, 24, 38, 37], GOLD, "#ffe066"),
    ([37, 38, 40, 39], RED_MID, "#ff4d4d"),
    ([39, 40, 42, 41], RED_DARK, "#ff4d4d"),

    # Правая нога
    ([23, 24, 44, 43], GOLD, "#ffe066"),
    ([43, 44, 46, 45], RED_MID, "#ff4d4d"),
    ([45, 46, 48, 47], RED_DARK, "#ff4d4d"),
]


class JarvisHUD:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("J.A.R.V.I.S.")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.92)
        self.root.configure(bg="#071019")
        self.root.geometry("410x490+20+20")

        self.root.bind("<ButtonPress-1>", self._start_move)
        self.root.bind("<B1-Motion>", self._do_move)
        self.root.bind("<Escape>", lambda e: self.force_quit())
        self.root.protocol("WM_DELETE_WINDOW", self.force_quit)

        self._x = 0
        self._y = 0
        self._closing = False
        self._anim_after_id = None
        self._stats_after_id = None
        self._ui_queue: queue.Queue = queue.Queue()

        self.angle = 0
        self.core_color = "#00f0ff"
        self.audio_level = 0.0

        self._build_ui()
        self._anim_after_id = self.root.after(45, self._animate_visuals)
        self._stats_after_id = self.root.after(200, self._update_stats)

    def _start_move(self, event):
        self._x = event.x
        self._y = event.y

    def _do_move(self, event):
        x = self.root.winfo_x() + event.x - self._x
        y = self.root.winfo_y() + event.y - self._y
        self.root.geometry(f"+{x}+{y}")

    def _build_ui(self):
        top = tk.Frame(self.root, bg="#071019")
        top.pack(fill="x", padx=12, pady=(10, 2))

        tk.Label(
            top, text="J.A.R.V.I.S. // MARK VII",
            fg="#00f0ff", bg="#071019", font=("Consolas", 11, "bold")
        ).pack(side="left")

        close_btn = tk.Button(
            top, text="✕", fg="white", bg="#a02020", bd=0,
            font=("Consolas", 10, "bold"), command=self.force_quit, width=3
        )
        close_btn.pack(side="right")

        self.time_var = tk.StringVar(value="00:00:00")
        tk.Label(top, textvariable=self.time_var, fg="#70ff90", bg="#071019", font=("Consolas", 10)).pack(side="right", padx=10)

        self.holo_canvas = tk.Canvas(self.root, width=380, height=195, bg="#071019", highlightthickness=0)
        self.holo_canvas.pack(pady=4)

        self.cpu_var = tk.StringVar(value="CPU LOAD: 0%")
        tk.Label(self.root, textvariable=self.cpu_var, fg="#00f0ff", bg="#071019", font=("Consolas", 9)).pack(anchor="w", padx=14)
        self.cpu_canvas = tk.Canvas(self.root, height=7, bg="#0d2233", highlightthickness=0)
        self.cpu_canvas.pack(fill="x", padx=14, pady=(1, 6))
        self.cpu_bar = self.cpu_canvas.create_rectangle(0, 0, 0, 7, fill="#00f0ff", width=0)

        self.ram_var = tk.StringVar(value="RAM LOAD: 0%")
        tk.Label(self.root, textvariable=self.ram_var, fg="#00f0ff", bg="#071019", font=("Consolas", 9)).pack(anchor="w", padx=14)
        self.ram_canvas = tk.Canvas(self.root, height=7, bg="#0d2233", highlightthickness=0)
        self.ram_canvas.pack(fill="x", padx=14, pady=(1, 8))
        self.ram_bar = self.ram_canvas.create_rectangle(0, 0, 0, 7, fill="#00f0ff", width=0)

        try:
            mics = win_voice.get_microphones() or []
        except Exception as exc:
            print(f"[HUD MIC ERROR] {exc}")
            mics = []

        self.mic_combo = ttk.Combobox(
            self.root, values=[f"{i}: {m}" for i, m in enumerate(mics)],
            state="readonly", font=("Consolas", 8)
        )
        if mics:
            self.mic_combo.current(0)
        self.mic_combo.bind("<<ComboboxSelected>>", self._on_mic_change)
        self.mic_combo.pack(fill="x", padx=14, pady=(2, 6))

        self.wake_var = tk.BooleanVar(value=getattr(config, "REQUIRE_WAKE_WORD", True))
        wake_chk = tk.Checkbutton(
            self.root, text="Откликаться только на слово «Джарвис»",
            variable=self.wake_var, command=self._toggle_wake,
            fg="#00f0ff", bg="#071019", selectcolor="#0d2233",
            activebackground="#071019", activeforeground="#00f0ff",
            font=("Consolas", 8)
        )
        wake_chk.pack(anchor="w", padx=12)

        self.status_var = tk.StringVar(value="STATUS: ИНИЦИАЛИЗАЦИЯ...")
        tk.Label(self.root, textvariable=self.status_var, fg="#70ff90", bg="#071019", font=("Consolas", 9, "bold")).pack(anchor="w", padx=14, pady=(4, 2))

        self.reply_var = tk.StringVar(value="Ожидаю ваших указаний, сэр.")
        tk.Label(
            self.root, textvariable=self.reply_var, fg="#d0f4ff", bg="#0c1c2b",
            font=("Consolas", 9), wraplength=375, justify="left", padx=8, pady=6
        ).pack(fill="both", expand=True, padx=14, pady=(2, 12))

    def _toggle_wake(self):
        config.REQUIRE_WAKE_WORD = self.wake_var.get()

    def _on_mic_change(self, event):
        selected = self.mic_combo.get()
        if selected and ":" in selected:
            try:
                config.MIC_INDEX = int(selected.split(":", 1)[0])
            except ValueError:
                pass

    def _drain_ui_queue(self):
        processed = 0
        while processed < 64:
            try:
                item = self._ui_queue.get_nowait()
            except queue.Empty:
                break
            processed += 1
            kind = item[0]
            if kind == "audio":
                self.audio_level = item[1]
            elif kind == "state":
                _, status, color, reply_text = item
                self.status_var.set(f"STATUS: {status}")
                self.core_color = color
                if reply_text is not None:
                    self.reply_var.set(reply_text)

    def _project_3d(self, x, y, z, rad, cx, cy):
        rx = x * math.cos(rad) - z * math.sin(rad)
        rz = x * math.sin(rad) + z * math.cos(rad)
        denom = max(0.5, 4.5 + rz)
        fov = 4.5 / denom
        px = cx + rx * 46 * fov
        py = cy + y * 46 * fov
        return px, py, rz

    def _animate_visuals(self):
        if self._closing:
            return
        try:
            self._drain_ui_queue()
            self.holo_canvas.delete("all")
            c = self.core_color if isinstance(self.core_color, str) and self.core_color.startswith("#") else "#00f0ff"
            level = max(0.0, min(1.0, float(self.audio_level)))

            # --- 1. ДУГОВОЙ РЕАКТОР (СЛЕВА) ---
            rx, ry = 88, 96
            outer_r = 56 + level * 6
            self.holo_canvas.create_oval(rx - outer_r, ry - outer_r, rx + outer_r, ry + outer_r, outline=c, width=1)
            for i in range(0, 360, 60):
                start = (i + self.angle) % 360
                self.holo_canvas.create_arc(
                    rx - 49, ry - 49, rx + 49, ry + 49,
                    start=start, extent=35, style="arc", outline=c, width=4
                )
            for i in range(0, 360, 90):
                start = (i - self.angle * 2) % 360
                self.holo_canvas.create_arc(
                    rx - 36, ry - 36, rx + 36, ry + 36,
                    start=start, extent=50, style="arc", outline=c, width=2
                )
            pulse = 15 + int(3 * math.sin(math.radians(self.angle * 4)) + level * 8)
            self.holo_canvas.create_oval(
                rx - pulse, ry - pulse, rx + pulse, ry + pulse,
                fill=c, outline="white", width=1
            )

            # Разделитель
            self.holo_canvas.create_line(180, 10, 180, 185, fill="#12384d", dash=(3, 3))

            # --- 2. ОБЪЁМНЫЙ КОСТЮМ ЖЕЛЕЗНОГО ЧЕЛОВЕКА MARK VII (СПРАВА) ---
            hx, hy = 280, 96
            rad = math.radians(self.angle)
            proj = [self._project_3d(vx, vy, vz, rad, hx, hy) for (vx, vy, vz) in SUIT_VERTS]

            self.holo_canvas.create_oval(hx - 54, hy + 76, hx + 54, hy + 90, outline="#184d69", width=1)
            self.holo_canvas.create_oval(hx - 36, hy + 79, hx + 36, hy + 87, outline=c, width=1.5)

            sorted_faces = sorted(
                SUIT_FACES,
                key=lambda f: sum(proj[idx][2] for idx in f[0]) / len(f[0]),
                reverse=True
            )

            for verts_idx, fill_col, out_col in sorted_faces:
                pts = []
                for idx in verts_idx:
                    px, py, _ = proj[idx]
                    pts.extend([px, py])
                self.holo_canvas.create_polygon(pts, fill=fill_col, outline=out_col, width=1)

            if proj[16][2] < 0.25:
                self.holo_canvas.create_line(
                    proj[49][0], proj[49][1], proj[50][0], proj[50][1],
                    fill="#00f5ff", width=3
                )
                self.holo_canvas.create_line(
                    proj[51][0], proj[51][1], proj[52][0], proj[52][1],
                    fill="#00f5ff", width=3
                )
                cx_r, cy_r = proj[16][0], proj[16][1]
                r_core = 6 + level * 3
                self.holo_canvas.create_oval(
                    cx_r - r_core, cy_r - r_core, cx_r + r_core, cy_r + r_core,
                    fill="#00f5ff", outline="white", width=1.5
                )

            for hand_idx in (30, 36):
                hx_p, hy_p, hz_p = proj[hand_idx]
                if hz_p < 0.35:
                    self.holo_canvas.create_oval(
                        hx_p - 3, hy_p - 3, hx_p + 3, hy_p + 3,
                        fill="#00f5ff", outline="white", width=1
                    )

            self.angle = (self.angle + 3) % 360
        except Exception as exc:
            print(f"[HUD ANIM ERROR] {exc}")
        finally:
            if not self._closing:
                self._anim_after_id = self.root.after(45, self._animate_visuals)

    def _update_stats(self):
        if self._closing:
            return
        try:
            cpu = float(win_system.get_cpu_usage() or 0)
            ram = float(win_system.get_ram_usage() or 0)
            now = datetime.datetime.now().strftime("%H:%M:%S")

            self.time_var.set(now)
            self.cpu_var.set(f"CPU LOAD: {cpu:.0f}%")
            self.ram_var.set(f"RAM LOAD: {ram:.0f}%")

            width = self.cpu_canvas.winfo_width() or 382
            self.cpu_canvas.coords(self.cpu_bar, 0, 0, max(0, int(width * cpu / 100)), 7)
            self.ram_canvas.coords(self.ram_bar, 0, 0, max(0, int(width * ram / 100)), 7)
        except Exception as exc:
            print(f"[HUD STATS ERROR] {exc}")
        finally:
            if not self._closing:
                self._stats_after_id = self.root.after(1000, self._update_stats)

    def set_audio_level(self, level: float):
        if self._closing:
            return
        val = max(0.0, min(1.0, float(level)))
        self._ui_queue.put(("audio", val))

    def set_state(self, status: str, color: str = "#00f0ff", reply_text: str | None = None):
        if self._closing:
            return
        self._ui_queue.put(("state", status, color, reply_text))

    def force_quit(self):
        self._closing = True
        for timer_id in (self._anim_after_id, self._stats_after_id):
            if timer_id is not None:
                try:
                    self.root.after_cancel(timer_id)
                except Exception:
                    pass
        try:
            self.root.destroy()
        except Exception:
            pass
        os._exit(0)

    def run(self):
        self.root.mainloop()
