import datetime
import math
import os
import tkinter as tk
from tkinter import ttk
import config
from core import win_system, win_voice

# 3D-вершины полноценной модели костюма Железного человека в полный рост (x, y, z)
SUIT_VERTS = [
    # Голова и шлем (0-6)
    (0.0, -1.75, 0.0),    # 0: макушка
    (-0.22, -1.55, 0.18), # 1: висок лев
    (0.22, -1.55, 0.18),  # 2: висок прав
    (-0.16, -1.32, 0.2),  # 3: скула лев
    (0.16, -1.32, 0.2),   # 4: скула прав
    (0.0, -1.25, 0.24),   # 5: подбородок
    (0.0, -1.52, -0.22),  # 6: затылок

    # Шея и плечи (7-12)
    (0.0, -1.15, 0.0),    # 7: основание шеи
    (-0.55, -1.05, 0.08), # 8: плечо лев перед
    (0.55, -1.05, 0.08),  # 9: плечо прав перед
    (-0.52, -1.05, -0.18),# 10: плечо лев зад
    (0.52, -1.05, -0.18), # 11: плечо прав зад
    (0.0, -1.05, -0.24),  # 12: верх спины

    # Грудь, реактор и торс (13-19)
    (-0.42, -0.68, 0.26), # 13: грудь лев
    (0.42, -0.68, 0.26),  # 14: грудь прав
    (0.0, -0.72, 0.30),   # 15: центр груди (ДУГОВОЙ РЕАКТОР)
    (-0.28, -0.20, 0.20), # 16: талия лев
    (0.28, -0.20, 0.20),  # 17: талия прав
    (-0.26, -0.20, -0.18),# 18: поясница лев
    (0.26, -0.20, -0.18), # 19: поясница прав

    # Таз (20-22)
    (-0.34, 0.08, 0.18),  # 20: бедро лев верх
    (0.34, 0.08, 0.18),   # 21: бедро прав верх
    (0.0, 0.16, 0.22),    # 22: центр пояса

    # Левая рука (23-26)
    (-0.72, -0.52, -0.05),# 23: локоть лев
    (-0.82, 0.05, 0.12),  # 24: запястье лев
    (-0.88, 0.22, 0.16),  # 25: ладонь лев (репульсор)

    # Правая рука (26-28)
    (0.72, -0.52, -0.05), # 26: локоть прав
    (0.82, 0.05, 0.12),   # 27: запястье прав
    (0.88, 0.22, 0.16),   # 28: ладонь прав (репульсор)

    # Левая нога (29-32)
    (-0.32, 0.85, 0.14),  # 29: колено лев
    (-0.35, 1.55, -0.04), # 30: щиколотка лев
    (-0.38, 1.72, 0.24),  # 31: носок сапога лев
    (-0.35, 1.72, -0.14), # 32: пятка лев

    # Правая нога (33-36)
    (0.32, 0.85, 0.14),   # 33: колено прав
    (0.35, 1.55, -0.04),  # 34: щиколотка прав
    (0.38, 1.72, 0.24),   # 35: носок сапога прав
    (0.35, 1.72, -0.14),  # 36: пятка прав

    # Глаза шлема (37-40)
    (-0.15, -1.46, 0.22), # 37: левый глаз внеш
    (-0.04, -1.45, 0.25), # 38: левый глаз внутр
    (0.04, -1.45, 0.25),  # 39: правый глаз внутр
    (0.15, -1.46, 0.22),  # 40: правый глаз внеш
]

SUIT_EDGES = [
    # Шлем
    (0,1), (0,2), (1,3), (2,4), (3,5), (4,5), (0,6), (1,6), (2,6), (5,7), (6,7),
    # Плечи и спина
    (7,8), (7,9), (8,10), (9,11), (10,12), (11,12), (7,12),
    # Броня груди и торса
    (8,13), (9,14), (13,15), (14,15), (13,16), (14,17), (15,16), (15,17),
    (10,18), (11,19), (12,18), (12,19), (16,18), (17,19),
    # Пояс и таз
    (16,20), (17,21), (16,22), (17,22), (20,22), (21,22), (18,20), (19,21),
    # Руки
    (8,23), (10,23), (23,24), (24,25),
    (9,26), (11,26), (26,27), (27,28),
    # Ноги и сапоги
    (20,29), (22,29), (29,30), (30,31), (30,32), (31,32),
    (21,33), (22,33), (33,34), (34,35), (34,36), (35,36),
]

EYE_EDGES = [(37,38), (39,40)]

class JarvisHUD:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("J.A.R.V.I.S.")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.90)
        self.root.configure(bg="#071019")
        self.root.geometry("400x470+20+20")

        self.root.bind("<ButtonPress-1>", self._start_move)
        self.root.bind("<B1-Motion>", self._do_move)
        self.root.bind("<Escape>", lambda e: self.force_quit())

        self.angle = 0
        self.core_color = "#00f0ff"
        self._build_ui()
        self._animate_visuals()
        self._update_stats()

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

        tk.Label(top, text="J.A.R.V.I.S. // MARK VII", fg="#00f0ff", bg="#071019", font=("Consolas", 11, "bold")).pack(side="left")

        close_btn = tk.Button(top, text="✕", fg="white", bg="#a02020", bd=0, font=("Consolas", 10, "bold"), command=self.force_quit, width=3)
        close_btn.pack(side="right")

        self.time_var = tk.StringVar(value="00:00:00")
        tk.Label(top, textvariable=self.time_var, fg="#70ff90", bg="#071019", font=("Consolas", 10)).pack(side="right", padx=10)

        # Увеличенный холст для реактора (слева) и костюма Железного человека в полный рост (справа)
        self.holo_canvas = tk.Canvas(self.root, width=370, height=175, bg="#071019", highlightthickness=0)
        self.holo_canvas.pack(pady=4)

        # CPU
        self.cpu_var = tk.StringVar(value="CPU LOAD: 0%")
        tk.Label(self.root, textvariable=self.cpu_var, fg="#00f0ff", bg="#071019", font=("Consolas", 9)).pack(anchor="w", padx=14)
        self.cpu_canvas = tk.Canvas(self.root, height=7, bg="#0d2233", highlightthickness=0)
        self.cpu_canvas.pack(fill="x", padx=14, pady=(1, 6))
        self.cpu_bar = self.cpu_canvas.create_rectangle(0, 0, 0, 7, fill="#00f0ff", width=0)

        # RAM
        self.ram_var = tk.StringVar(value="RAM LOAD: 0%")
        tk.Label(self.root, textvariable=self.ram_var, fg="#00f0ff", bg="#071019", font=("Consolas", 9)).pack(anchor="w", padx=14)
        self.ram_canvas = tk.Canvas(self.root, height=7, bg="#0d2233", highlightthickness=0)
        self.ram_canvas.pack(fill="x", padx=14, pady=(1, 8))
        self.ram_bar = self.ram_canvas.create_rectangle(0, 0, 0, 7, fill="#00f0ff", width=0)

        # Выбор микрофона
        mics = win_voice.get_microphones()
        self.mic_combo = ttk.Combobox(self.root, values=[f"{i}: {m}" for i, m in enumerate(mics)], state="readonly", font=("Consolas", 8))
        if mics:
            self.mic_combo.current(0)
        self.mic_combo.bind("<<ComboboxSelected>>", self._on_mic_change)
        self.mic_combo.pack(fill="x", padx=14, pady=(2, 6))

        self.wake_var = tk.BooleanVar(value=config.REQUIRE_WAKE_WORD)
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
            font=("Consolas", 9), wraplength=365, justify="left", padx=8, pady=6
        ).pack(fill="both", expand=True, padx=14, pady=(2, 12))

    def _toggle_wake(self):
        config.REQUIRE_WAKE_WORD = self.wake_var.get()

    def _on_mic_change(self, event):
        selected = self.mic_combo.get()
        if selected:
            config.MIC_INDEX = int(selected.split(":")[0])

    def _project_3d(self, x, y, z, rad, cx, cy):
        rx = x * math.cos(rad) - z * math.sin(rad)
        rz = x * math.sin(rad) + z * math.cos(rad)
        fov = 4.2 / (4.2 + rz)
        px = cx + rx * 42 * fov
        py = cy + y * 42 * fov
        return px, py

    def _animate_visuals(self):
        self.holo_canvas.delete("all")
        c = self.core_color

        # --- 1. ДУГОВОЙ РЕАКТОР (СЛЕВА) ---
        rx, ry = 85, 88
        self.holo_canvas.create_oval(rx-54, ry-54, rx+54, ry+54, outline=c, width=1)
        for i in range(0, 360, 60):
            start = (i + self.angle) % 360
            self.holo_canvas.create_arc(rx-47, ry-47, rx+47, ry+47, start=start, extent=35, style="arc", outline=c, width=4)
        for i in range(0, 360, 90):
            start = (i - self.angle * 2) % 360
            self.holo_canvas.create_arc(rx-34, ry-34, rx+34, ry+34, start=start, extent=50, style="arc", outline=c, width=2)
        pulse = 15 + int(3 * math.sin(math.radians(self.angle * 4)))
        self.holo_canvas.create_oval(rx-pulse, ry-pulse, rx+pulse, ry+pulse, fill=c, outline="white", width=1)

        # Разделитель
        self.holo_canvas.create_line(175, 10, 175, 165, fill="#12384d", dash=(3, 3))

        # --- 2. 3D-МОДЕЛЬ ЖЕЛЕЗНОГО ЧЕЛОВЕКА В ПОЛНЫЙ РОСТ (СПРАВА) ---
        hx, hy = 272, 88
        rad = math.radians(self.angle)
        proj = [self._project_3d(vx, vy, vz, rad, hx, hy) for (vx, vy, vz) in SUIT_VERTS]

        # Голографическая платформа под ногами
        self.holo_canvas.create_oval(hx-48, hy+68, hx+48, hy+80, outline="#184d69", width=1)
        self.holo_canvas.create_oval(hx-32, hy+71, hx+32, hy+77, outline=c, width=1)

        # Каркас брони
        for a, b in SUIT_EDGES:
            self.holo_canvas.create_line(proj[a][0], proj[a][1], proj[b][0], proj[b][1], fill=c, width=1.4)

        # Светящиеся глаза
        glow = "#ffffff" if c == "#00f0ff" else "#ffdd55"
        for a, b in EYE_EDGES:
            self.holo_canvas.create_line(proj[a][0], proj[a][1], proj[b][0], proj[b][1], fill=glow, width=2.5)

        # Светящийся реактор на груди (вершина 15) и репульсоры на ладонях (25, 28)
        for idx, r_size in [(15, 4), (25, 2.5), (28, 2.5)]:
            px, py = proj[idx]
            self.holo_canvas.create_oval(px-r_size, py-r_size, px+r_size, py+r_size, fill=glow, outline=c, width=1)

        self.angle = (self.angle + 3) % 360
        self.root.after(45, self._animate_visuals)

    def _update_stats(self):
        cpu = win_system.get_cpu_usage()
        ram = win_system.get_ram_usage()
        now = datetime.datetime.now().strftime("%H:%M:%S")

        self.time_var.set(now)
        self.cpu_var.set(f"CPU LOAD: {cpu}%")
        self.ram_var.set(f"RAM LOAD: {ram}%")

        width = self.cpu_canvas.winfo_width() or 372
        self.cpu_canvas.coords(self.cpu_bar, 0, 0, int(width * cpu / 100), 7)
        self.ram_canvas.coords(self.ram_bar, 0, 0, int(width * ram / 100), 7)

        self.root.after(1000, self._update_stats)

    def set_state(self, status: str, color: str = "#00f0ff", reply_text: str | None = None):
        self.status_var.set(f"STATUS: {status}")
        self.core_color = color
        if reply_text is not None:
            self.reply_var.set(reply_text)

    def force_quit(self):
        self.root.destroy()
        os._exit(0)

    def run(self):
        self.root.mainloop()
