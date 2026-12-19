import ctypes
import os
import threading
import time
import urllib.parse
import webbrowser

user32 = ctypes.windll.user32

VK_VOLUME_MUTE = 0xAD
VK_VOLUME_DOWN = 0xAE
VK_VOLUME_UP = 0xAF
VK_LWIN = 0x5B
VK_D = 0x44

def _press_key(hex_key):
    user32.keybd_event(hex_key, 0, 0, 0)
    time.sleep(0.02)
    user32.keybd_event(hex_key, 0, 2, 0)

def minimize_all_windows():
    user32.keybd_event(VK_LWIN, 0, 0, 0)
    user32.keybd_event(VK_D, 0, 0, 0)
    time.sleep(0.05)
    user32.keybd_event(VK_D, 0, 2, 0)
    user32.keybd_event(VK_LWIN, 0, 2, 0)

def set_volume_level(percent: int):
    for _ in range(50):
        _press_key(VK_VOLUME_DOWN)
    for _ in range(int(percent / 2)):
        _press_key(VK_VOLUME_UP)

def mute_audio():
    _press_key(VK_VOLUME_MUTE)

def execute_action(action_type: str, arg: str = "", on_timer_done=None) -> str:
    action_type = action_type.upper()

    if action_type == "DEV":
        minimize_all_windows()
        time.sleep(0.3)
        set_volume_level(40)
        webbrowser.open("https://github.com")
        return "ПРОТОКОЛ: РАЗРАБОТЧИК"

    elif action_type == "GAME":
        minimize_all_windows()
        time.sleep(0.3)
        set_volume_level(85)
        os.system("start steam://open/games")
        return "ПРОТОКОЛ: ИГРОВОЙ РЕЖИМ"

    elif action_type == "CHILL":
        set_volume_level(80)
        webbrowser.open("https://youtube.com")
        return "ПРОТОКОЛ: ОТДЫХ"

    elif action_type == "STEALTH":
        mute_audio()
        minimize_all_windows()
        return "ПРОТОКОЛ: СТЕЛС"

    elif action_type == "CLEAN":
        os.system("taskkill /f /im msedge.exe >nul 2>&1")
        return "ПРОТОКОЛ: ОПТИМИЗАЦИЯ"

    elif action_type == "LOCK":
        user32.LockWorkStation()
        return "СИСТЕМА ЗАБЛОКИРОВАНА"

    elif action_type == "SEARCH" and arg:
        q = urllib.parse.quote(arg)
        webbrowser.open("https://" + "google.com" + q)
        return f"ПОИСК: {arg[:20]}"

    elif action_type == "YOUTUBE" and arg:
        q = urllib.parse.quote(arg)
        webbrowser.open("https://" + "youtube.com" + q)
        return f"YOUTUBE: {arg[:20]}"

    elif action_type == "TIMER" and arg.isdigit():
        minutes = int(arg)
        def _timer_thread():
            time.sleep(minutes * 60)
            if on_timer_done:
                on_timer_done(f"Сэр, время вышло! Прошло {minutes} минут.")
        threading.Thread(target=_timer_thread, daemon=True).start()
        return f"ТАЙМЕР: {minutes} МИН."

    return ""
