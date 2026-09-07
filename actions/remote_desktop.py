"""Remote desktop control module using pyautogui and PIL."""
import os
import tempfile
import pyautogui
from PIL import ImageGrab

# Disable pyautogui safety pause delay for faster execution (keep failsafe enabled)
pyautogui.PAUSE = 0.3
pyautogui.FAILSAFE = True


def get_screen_size() -> tuple[int, int]:
    """Return (width, height) of the main screen."""
    return pyautogui.size()


def take_screenshot(filepath: str = None) -> str:
    """Capture desktop screenshot and save to PNG file."""
    if not filepath:
        temp_dir = tempfile.gettempdir()
        filepath = os.path.join(temp_dir, "jarvis_screenshot.png")
    
    img = ImageGrab.grab()
    img.save(filepath, format="PNG")
    return filepath


def mouse_click(x: int, y: int, button: str = "left", clicks: int = 1) -> str:
    """Click at screen coordinates (x, y)."""
    try:
        pyautogui.click(x=x, y=y, button=button, clicks=clicks)
        return f"Clicked {button} button at ({x}, {y})"
    except Exception as e:
        return f"Error clicking at ({x}, {y}): {e}"


def mouse_move(x: int, y: int) -> str:
    """Move mouse cursor to (x, y)."""
    try:
        pyautogui.moveTo(x, y)
        return f"Moved mouse to ({x}, {y})"
    except Exception as e:
        return f"Error moving mouse: {e}"


def mouse_scroll(clicks: int) -> str:
    """Scroll mouse wheel up (positive) or down (negative)."""
    try:
        pyautogui.scroll(clicks)
        direction = "up" if clicks > 0 else "down"
        return f"Scrolled {direction} by {abs(clicks)} units"
    except Exception as e:
        return f"Error scrolling: {e}"


def type_text(text: str) -> str:
    """Type text into current focused window."""
    try:
        pyautogui.write(text, interval=0.02)
        return f"Typed: '{text}'"
    except Exception as e:
        return f"Error typing text: {e}"


def press_key(key: str) -> str:
    """Press a single key or shortcut (e.g. 'enter', 'space', 'volumemute', 'volumeup', 'volumedown', 'ctrl+c')."""
    try:
        if "+" in key:
            keys = [k.strip() for k in key.split("+")]
            pyautogui.hotkey(*keys)
        else:
            pyautogui.press(key)
        return f"Pressed key: {key}"
    except Exception as e:
        return f"Error pressing key {key}: {e}"


def adjust_volume(action: str) -> str:
    """Adjust system volume: 'up', 'down', 'mute'."""
    action = action.lower()
    if action in ("up", "+"):
        pyautogui.press("volumeup", presses=5)
        return "Volume increased"
    elif action in ("down", "-"):
        pyautogui.press("volumedown", presses=5)
        return "Volume decreased"
    elif action in ("mute", "unmute", "toggle"):
        pyautogui.press("volumemute")
        return "Volume muted/unmuted"
    else:
        return f"Unknown volume command: {action}"


def close_tab() -> str:
    """Close active browser tab (Ctrl+W)."""
    try:
        pyautogui.hotkey("ctrl", "w")
        return "Closed active tab"
    except Exception as e:
        return f"Error closing tab: {e}"


def close_window() -> str:
    """Close active window (Alt+F4)."""
    try:
        pyautogui.hotkey("alt", "f4")
        return "Closed active window"
    except Exception as e:
        return f"Error closing window: {e}"


def close_app_name(app_name: str) -> str:
    """Force close an application by process name."""
    import subprocess
    name = app_name.lower().strip()
    if not name.endswith(".exe"):
        name += ".exe"
    try:
        subprocess.run(f"taskkill /IM {name} /F", shell=True, check=True)
        return f"Closed {app_name}"
    except Exception as e:
        return f"Could not close {app_name}: {e}"


def media_control(action: str) -> str:
    """Media control: 'play', 'pause', 'next', 'previous'."""
    action = action.lower().strip()
    try:
        if action in ("play", "pause", "toggle"):
            pyautogui.press("playpause")
            return "Toggled play/pause"
        elif action in ("next", "skip"):
            pyautogui.press("nexttrack")
            return "Skipped to next track"
        elif action in ("prev", "previous", "back"):
            pyautogui.press("prevtrack")
            return "Skipped to previous track"
        return f"Unknown media action: {action}"
    except Exception as e:
        return f"Error controlling media: {e}"


def system_control(action: str) -> str:
    """System control: 'lock', 'sleep', 'shutdown', 'desktop'."""
    import os
    action = action.lower().strip()
    try:
        if action == "lock":
            os.system("rundll32.exe user32.dll,LockWorkStation")
            return "Laptop locked"
        elif action == "desktop":
            pyautogui.hotkey("win", "d")
            return "Toggled desktop view"
        elif action == "sleep":
            os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
            return "Putting laptop to sleep"
        elif action == "shutdown":
            os.system("shutdown /s /t 30")
            return "Laptop will shutdown in 30 seconds (send 'cancel shutdown' to stop)"
        elif action in ("cancel shutdown", "abort shutdown"):
            os.system("shutdown /a")
            return "Shutdown cancelled"
        return f"Unknown system command: {action}"
    except Exception as e:
        return f"Error executing system command: {e}"


def open_chat(target: str) -> str:
    """Switch or open a chat in WhatsApp/Chat apps by index (1, 2, 3...) or name ('DSA daily')."""
    import time
    target_clean = target.strip()
    
    # If index specified: e.g. "1", "2", "3"
    if target_clean.isdigit():
        idx = int(target_clean)
        # Approximate Y position for chats listed on left sidebar (1080p layout)
        base_x = 160
        base_y = 270
        y_offset = 85
        click_y = base_y + (idx - 1) * y_offset
        try:
            pyautogui.click(x=base_x, y=click_y)
            return f"Opened chat #{idx} (click at {base_x}, {click_y})"
        except Exception as e:
            return f"Error opening chat #{idx}: {e}"
    else:
        # Search by chat name using Ctrl+F
        try:
            pyautogui.hotkey("ctrl", "f")
            time.sleep(0.2)
            pyautogui.write(target_clean, interval=0.02)
            time.sleep(0.3)
            pyautogui.press("enter")
            return f"Searched and opened chat '{target_clean}'"
        except Exception as e:
            return f"Error opening chat '{target_clean}': {e}"


