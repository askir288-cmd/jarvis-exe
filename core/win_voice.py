import subprocess
import speech_recognition as sr
import config

def get_microphones() -> list[str]:
    return sr.Microphone.list_microphone_names()

def listen() -> str:
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone(device_index=config.MIC_INDEX) as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.4)
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
        return recognizer.recognize_google(audio, language="ru-RU")
    except Exception:
        return ""

def speak(text: str):
    if not text:
        return
    clean_text = text.replace('"', '').replace("'", "").replace("\n", " ")
    ps_command = f'Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.Rate = 2; $s.Speak("{clean_text}");'
    startupinfo = subprocess.STARTUPINFO()
    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    subprocess.run(["powershell", "-Command", ps_command], startupinfo=startupinfo)
