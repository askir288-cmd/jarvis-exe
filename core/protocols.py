import ctypes
import json
import os
import threading
import time
import urllib.parse
import urllib.request
import webbrowser

user32 = ctypes.windll.user32

# Коды клавиш Windows
VK_TAB = 0x09
VK_MENU = 0x12      # Alt
VK_SHIFT = 0x10
VK_CONTROL = 0x11
VK_ESCAPE = 0x1B
VK_F4 = 0x73
VK_LWIN = 0x5B
VK_D = 0x44
VK_E = 0x45
VK_I = 0x49
VK_S = 0x53
VK_VOLUME_MUTE = 0xAD
VK_VOLUME_DOWN = 0xAE
VK_VOLUME_UP = 0xAF

SW_MINIMIZE = 6
SW_MAXIMIZE = 3

WMO_CODES = {
    0: "ясно", 1: "преимущественно ясно", 2: "переменная облачность", 3: "пасмурно",
    45: "туман", 48: "изморозь", 51: "слабая морось", 53: "морось", 55: "сильная морось",
    61: "небольшой дождь", 63: "дождь", 65: "сильный дождь",
    71: "небольшой снег", 73: "снег", 75: "сильный снег", 77: "снежные зёрна",
    80: "ливень", 81: "сильный ливень", 85: "снегопад", 86: "сильный снегопад",
    95: "гроза", 96: "гроза с градом"
}

def _press_key(hex_key):
    user32.keybd_event(hex_key, 0, 0, 0)
    time.sleep(0.02)
    user32.keybd_event(hex_key, 0, 2, 0)

def _combo(*keys):
    for k in keys:
        user32.keybd_event(k, 0, 0, 0)
        time.sleep(0.02)
    for k in reversed(keys):
        user32.keybd_event(k, 0, 2, 0)
        time.sleep(0.02)

def set_volume_level(percent: int):
    for _ in range(50):
        _press_key(VK_VOLUME_DOWN)
    for _ in range(int(percent / 2)):
        _press_key(VK_VOLUME_UP)

def get_weather(city: str = "") -> str:
    target_city = city.strip() or "Новокузнецк"
    try:
        # 1. Находим координаты города через Open-Meteo Geocoding
        q = urllib.parse.quote(target_city)
        geo_url = f"https://open-meteo.com{q}&count=1&language=ru&format=json"
        req_geo = urllib.request.Request(geo_url, headers={"User-Agent": "JarvisHUD/2.0"})
        with urllib.request.urlopen(req_geo, timeout=10) as resp:
            geo_data = json.loads(resp.read().decode("utf-8"))

        if not geo_data.get("results"):
            return f"Сэр, город {target_city} не найден на метеокарте."

        loc = geo_data["results"][0]
        lat, lon, city_name = loc["latitude"], loc["longitude"], loc["name"]

        # 2. Запрашиваем текущую погоду по координатам
        w_url = (
            f"https://open-meteo.com?"
            f"latitude={lat}&longitude={lon}&current=temperature_2m,apparent_temperature,weather_code,wind_speed_10m&wind_speed_unit=ms"
        )
        req_w = urllib.request.Request(w_url, headers={"User-Agent": "JarvisHUD/2.0"})
        with urllib.request.urlopen(req_w, timeout=10) as resp:
            w_data = json.loads(resp.read().decode("utf-8"))

        curr = w_data["current"]
        temp = round(curr["temperature_2m"])
        feels = round(curr["apparent_temperature"])
        wind = round(curr["wind_speed_10m"])
        desc = WMO_CODES.get(curr["weather_code"], "без существенных осадков")

        sign_t = "+" if temp > 0 else ""
        sign_f = "+" if feels > 0 else ""
        return f"Сэр, в городе {city_name} сейчас {desc}, температура {sign_t}{temp} градусов, ощущается как {sign_f}{feels}, ветер {wind} метров в секунду."
    except Exception:
        return "Сэр, метеодатчики временно недоступны."

def execute_action(action_type: str, arg: str = "", on_speak=None) -> str:
    act = action_type.upper()

    # --- БОЕВЫЕ ПРОТОКОЛЫ ---
    if act == "DEV":
        _combo(VK_LWIN, VK_D)
        time.sleep(0.3)
        set_volume_level(40)
        webbrowser.open("https://github.com")
        return "ПРОТОКОЛ: РАЗРАБОТЧИК"

    elif act == "GAME":
        _combo(VK_LWIN, VK_D)
        time.sleep(0.3)
        set_volume_level(85)
        os.system("start steam://open/games")
        return "ПРОТОКОЛ: ИГРОВОЙ РЕЖИМ"

    elif act == "CHILL":
        set_volume_level(80)
        webbrowser.open("https://youtube.com")
        return "ПРОТОКОЛ: ОТДЫХ"

    elif act == "STEALTH":
        _press_key(VK_VOLUME_MUTE)
        _combo(VK_LWIN, VK_D)
        return "ПРОТОКОЛ: СТЕЛС"

    elif act == "CLEAN":
        os.system("taskkill /f /im msedge.exe >nul 2>&1")
        return "ПРОТОКОЛ: ОПТИМИЗАЦИЯ"

    # --- УПРАВЛЕНИЕ ОКНАМИ ---
    elif act == "MIN_ACTIVE":
        hwnd = user32.GetForegroundWindow()
        if hwnd:
            user32.ShowWindow(hwnd, SW_MINIMIZE)
        return "ОКНО СВЕРНУТО"

    elif act == "MAX_ACTIVE":
        hwnd = user32.GetForegroundWindow()
        if hwnd:
            user32.ShowWindow(hwnd, SW_MAXIMIZE)
        return "ОКНО РАЗВЁРНУТО"

    elif act == "CLOSE_ACTIVE":
        _combo(VK_MENU, VK_F4)
        return "ОКНО ЗАКРЫТО"

    elif act == "SWITCH_WIN":
        _combo(VK_MENU, VK_TAB)
        return "ПЕРЕКЛЮЧЕНИЕ ОКНА"

    # --- СИСТЕМНЫЕ ФУНКЦИИ WINDOWS ---
    elif act == "VOL_UP":
        for _ in range(5):
            _press_key(VK_VOLUME_UP)
        return "ГРОМКОСТЬ ВЫШЕ"

    elif act == "VOL_DOWN":
        for _ in range(5):
            _press_key(VK_VOLUME_DOWN)
        return "ГРОМКОСТЬ НИЖЕ"

    elif act == "MUTE":
        _press_key(VK_VOLUME_MUTE)
        return "ЗВУК ПЕРЕКЛЮЧЁН"

    elif act == "SCREENSHOT":
        _combo(VK_LWIN, VK_SHIFT, VK_S)
        return "ИНСТРУМЕНТ СКРИНШОТА"

    elif act == "TASKMGR":
        _combo(VK_CONTROL, VK_SHIFT, VK_ESCAPE)
        return "ДИСПЕТЧЕР ЗАДАЧ"

    elif act == "EXPLORER":
        _combo(VK_LWIN, VK_E)
        return "ПРОВОДНИК ОТКРЫТ"

    elif act == "SETTINGS":
        _combo(VK_LWIN, VK_I)
        return "ПАРАМЕТРЫ WINDOWS"

    # --- ПИТАНИЕ ПК ---
    elif act == "LOCK":
        user32.LockWorkStation()
        return "ЭКРАН ЗАБЛОКИРОВАН"

    elif act == "SLEEP":
        os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
        return "СПЯЩИЙ РЕЖИМ"

    elif act == "SHUTDOWN":
        os.system("shutdown /s /t 30")
        return "ВЫКЛЮЧЕНИЕ ЧЕРЕЗ 30 СЕК."

    elif act == "RESTART":
        os.system("shutdown /r /t 30")
        return "ПЕРЕЗАГРУЗКА ЧЕРЕЗ 30 СЕК."

    elif act == "CANCEL_OFF":
        os.system("shutdown /a")
        return "ОТКЛЮЧЕНИЕ ОТМЕНЕНО"

    # --- ИНТЕРНЕТ, ПОГОДА И ТАЙМЕР ---
    elif act == "WEATHER":
        weather_text = get_weather(arg)
        if on_speak:
            on_speak(weather_text)
        return "СВОДКА ПОГОДЫ"

    elif act == "SEARCH" and arg:
        q = urllib.parse.quote(arg)
        webbrowser.open("https://" + "google.com" + q)
        return f"ПОИСК: {arg[:18]}"

    elif act == "YOUTUBE" and arg:
        q = urllib.parse.quote(arg)
        webbrowser.open("https://" + "youtube.com" + q)
        return f"YOUTUBE: {arg[:18]}"

    elif act == "TIMER" and arg.isdigit():
        minutes = int(arg)
        def _timer_thread():
            time.sleep(minutes * 60)
            if on_speak:
                on_speak(f"Сэр, время вышло! Прошло {minutes} минут.")
        threading.Thread(target=_timer_thread, daemon=True).start()
        return f"ТАЙМЕР: {minutes} МИН."

    return ""
