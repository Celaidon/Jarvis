import subprocess
import os
import webbrowser

APP_MAP = {
    "vs code": "code",
    "vscode": "code",
    "code": "code",
    "chrome": "chrome",
    "brave": r"C:\Users\VANI MISHRA\AppData\Local\BraveSoftware\Brave-Browser\Application\brave.exe",
    "notepad": "notepad",
    "calculator": "calc",
    "calc": "calc",
    "whatsapp": "whatsapp:",
    "spotify": "https://open.spotify.com",
    "edge": "msedge",
    "microsoft edge": "msedge",
    "explorer": "explorer",
    "file explorer": "explorer",
    "files": "explorer",
    "settings": "ms-settings:",
    "terminal": "wt",
    "cmd": "cmd",
    "command prompt": "cmd",
    "powershell": "powershell",
    "task manager": "taskmgr",
    "paint": "mspaint",
    "word": "winword",
    "excel": "excel",
    "powerpoint": "powerpnt",
}


def open_app(app_name: str) -> str:
    key = app_name.lower().strip()
    if key.startswith("open "):
        key = key[5:].strip()
    
    command = APP_MAP.get(key, key)
    try:
        if command.startswith("http://") or command.startswith("https://"):
            webbrowser.open(command)
            return f"Opening {app_name} in web browser"
        elif os.path.exists(command):
            subprocess.Popen([command])
        else:
            subprocess.Popen(f'start "" "{command}"', shell=True)
        return f"Opening {app_name}"
    except Exception as e:
        return f"Could not open {app_name}: {e}"