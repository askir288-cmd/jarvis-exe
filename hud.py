import datetime
import math
import os
import tkinter as tk
from tkinter import ttk
import config
from core import win_system, win_voice

class JarvisHUD:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("J.A.R.V.I.S.")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.90)
        self.root.configure(bg="#071019")
        self.root.geometry("380x420+20+20")

        self.root.bind("<ButtonPress-1>", self._start_move)
        self.root.bind("<B1-Motion>", self._do_move)
        self.root.bind("<Escape>", lambda e: self.force_quit())

        self.angle = 0
        self.core_color = "#00f0ff"
        self._build_ui()
        self._animate_reactor()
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

        self.reactor = tk.Canvas(self.root, width=120, height=120, bg="#071019", highlightthickness=0)
        self.reactor.pack(pady=4)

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
            font=("Consolas", 9), wraplength=345, justify="left", padx=8, pady=6
        ).pack(fill="both", expand=True, padx=14, pady=(2, 12))

    def _toggle_wake(self):
        config.REQUIRE_WAKE_WORD = self.wake_var.get()

    def _on_mic_change(self, event):
        selected = self.mic_combo.get()
        if selected:
            config.MIC_INDEX = int(selected.split(":")[0])

    def _animate_reactor(self):
        self.reactor.delete("all")
        cx, cy = 60, 60
        c = self.core_color

        self.reactor.create_oval(10, 10, 110, 110, outline=c, width=1)
        for i in range(0, 360, 60):
            start = (i + self.angle) % 360
            self.reactor.create_arc(16, 16, 104, 104, start=start, extent=35, style="arc", outline=c, width=4)

        for i in range(0, 360, 90):
            start = (i - self.angle * 2) % 360
            self.reactor.create_arc(28, 28, 92, 92, start=start, extent=50, style="arc", outline=c, width=2)

        pulse = 14 + int(3 * math.sin(math.radians(self.angle * 4)))
        self.reactor.create_oval(cx - pulse, cy - pulse, cx + pulse, cy + pulse, fill=c, outline="white", width=1)

        self.angle = (self.angle + 4) % 360
        self.root.after(50, self._animate_reactor)

    def _update_stats(self):
        cpu = win_system.get_cpu_usage()
        ram = win_system.get_ram_usage()
        now = datetime.datetime.now().strftime("%H:%M:%S")

        self.time_var.set(now)
        self.cpu_var.set(f"CPU LOAD: {cpu}%")
        self.ram_var.set(f"RAM LOAD: {ram}%")

        width = self.cpu_canvas.winfo_width() or 352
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
