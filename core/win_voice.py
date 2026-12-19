import subprocess
import threading
import speech_recognition as sr
import config

_last_audio_level = 0.0
_level_lock = threading.Lock()


def get_microphones() -> list[str]:
    try:
        names = sr.Microphone.list_microphone_names()
        return list(names) if names else []
    except Exception as exc:
        print(f"[WIN_VOICE MIC ERROR] {exc}")
        return []


def get_audio_level() -> float:
    with _level_lock:
        return _last_audio_level


def _set_audio_level(value: float) -> None:
    clamped = max(0.0, min(1.0, float(value)))
    with _level_lock:
        global _last_audio_level
        _last_audio_level = clamped


def listen() -> str:
    recognizer = sr.Recognizer()
    try:
        device_idx = getattr(config, "MIC_INDEX", None)
        with sr.Microphone(device_index=device_idx) as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.4)
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)

        raw = audio.get_raw_data()
        if raw:
            # Лёгкая оценка громкости для пульсации реактора
            samples = raw[:4096]
            peak = max(abs(b - 128) for b in samples) / 128.0 if samples else 0.0
            _set_audio_level(peak)

        return recognizer.recognize_google(audio, language="ru-RU")
    except Exception:
        _set_audio_level(0.0)
        return ""


def speak(text: str, blocking: bool = False):
    if not text:
        return

    clean_text = (
        str(text)
        .replace('"', "")
        .replace("'", "")
        .replace("\r", " ")
        .replace("\n", " ")
        .strip()
    )
    if not clean_text:
        return

    ps_command = (
        "Add-Type -AssemblyName System.Speech; "
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        "$s.Rate = 2; "
        f'$s.Speak("{clean_text}");'
    )

    def _worker():
        _set_audio_level(0.65)
        try:
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_command],
                startupinfo=startupinfo,
                timeout=25,
                check=False,
            )
        except Exception as exc:
            print(f"[WIN_VOICE SPEAK ERROR] {exc}")
        finally:
            _set_audio_level(0.0)

    if blocking:
        _worker()
    else:
        threading.Thread(target=_worker, daemon=True).start()
