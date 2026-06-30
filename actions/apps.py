import subprocess
import os

APP_MAP = {
    "vs code": "code",
    "vscode": "code",
    "chrome": "chrome",
    "brave": r"C:\Users\VANI MISHRA\AppData\Local\BraveSoftware\Brave-Browser\Application\brave.exe",
    "notepad": "notepad",
    "calculator": "calc",
}


def open_app(app_name: str) -> str:
    key = app_name.lower().strip()
    command = APP_MAP.get(key, key)
    try:
        subprocess.Popen(command, shell=True)
        return f"Opening {app_name}"
    except Exception as e:
        return f"Could not open {app_name}: {e}"