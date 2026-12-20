"""Command execution layer for apps, web, system, files, and information."""

from __future__ import annotations

import ctypes
import os
import subprocess
import time
import webbrowser
from datetime import datetime
from pathlib import Path
from urllib.parse import quote_plus
from xml.etree import ElementTree

import psutil
import pyautogui
import pygetwindow as gw
import pywhatkit
import requests
import wikipedia

from .config import APP_COMMANDS, APP_PROCESSES, COMMON_WEBSITES, NEWS_API_KEY, WINDOWS_FOLDERS
from .productivity import ProductivityManager


class ActionExecutor:
    """Runs concrete actions after a command has been interpreted."""

    def __init__(self) -> None:
        self.productivity = ProductivityManager()
        self.last_opened_site: str | None = None

    def open_application(self, app_name: str) -> str:
        command = APP_COMMANDS.get(app_name)
        if not command:
            return f"I do not know how to open {app_name}."
        try:
            # On Windows, shell launch resolves common app aliases such as
            # chrome, code, calc, and msedge more reliably than PATH-only launch.
            subprocess.Popen(" ".join(command), shell=True)
            return f"Opening {app_name}."
        except FileNotFoundError:
            return f"{app_name} was not found. Add it to PATH or update APP_COMMANDS."
        except Exception as exc:
            return f"I could not open {app_name}: {exc}"

    def close_application(self, app_name: str, force: bool = False) -> str:
        process_name = APP_PROCESSES.get(app_name, f"{app_name}.exe")
        closed = 0
        for proc in psutil.process_iter(["name"]):
            try:
                if proc.info["name"] and proc.info["name"].lower() == process_name.lower():
                    proc.kill() if force else proc.terminate()
                    closed += 1
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        if closed:
            return f"Closed {app_name}."
        return f"I could not find a running {app_name} process."

    def open_website(self, name: str) -> str:
        url = COMMON_WEBSITES.get(name)
        if not url:
            return f"I do not have a saved website named {name}."
        webbrowser.open(url)
        self.last_opened_site = name
        return f"Opening {name}."

    def google_search(self, query: str) -> str:
        webbrowser.open(f"https://www.google.com/search?q={quote_plus(query)}")
        self.last_opened_site = "google"
        return f"Searching Google for {query}."

    def youtube_search(self, query: str) -> str:
        pywhatkit.playonyt(query)
        self.last_opened_site = "youtube"
        return f"Searching YouTube for {query}."

    def close_website_tab(self, site_name: str = "") -> str:
        """Close a browser tab/window whose title contains the requested site.

        Websites are not standalone processes. This focuses a matching browser
        window and sends Ctrl+W, which closes the active tab in that window.
        """
        target = (site_name or self.last_opened_site or "").lower().strip()
        if not target:
            return "Tell me which website or tab to close."

        title_keywords = {
            "youtube": ("youtube",),
            "gmail": ("gmail", "inbox"),
            "github": ("github",),
            "chatgpt": ("chatgpt", "openai"),
            "google": ("google",),
        }.get(target, (target,))

        try:
            windows = [window for window in gw.getAllWindows() if window.title]
        except Exception as exc:
            return f"I could not inspect browser windows: {exc}"

        for window in windows:
            title = window.title.lower()
            if any(keyword in title for keyword in title_keywords):
                try:
                    if window.isMinimized:
                        window.restore()
                    window.activate()
                    time.sleep(0.25)
                    pyautogui.hotkey("ctrl", "w")
                    return f"Closed the {target} tab."
                except Exception as exc:
                    return f"I found {target}, but could not close the tab: {exc}"

        return f"I could not find an open {target} tab."

    def wikipedia_summary(self, topic: str) -> str:
        try:
            return wikipedia.summary(topic, sentences=2, auto_suggest=True)
        except Exception as exc:
            return f"I could not find a Wikipedia summary for {topic}: {exc}"

    def weather(self, location: str = "") -> str:
        target = quote_plus(location or "auto")
        try:
            response = requests.get(f"https://wttr.in/{target}?format=3", timeout=10)
            response.raise_for_status()
            return response.text.strip()
        except Exception:
            return "I could not get weather information right now."

    def news(self) -> str:
        try:
            if NEWS_API_KEY:
                url = f"https://newsapi.org/v2/top-headlines?country=us&pageSize=5&apiKey={NEWS_API_KEY}"
                articles = requests.get(url, timeout=10).json().get("articles", [])
                headlines = [article["title"] for article in articles[:5]]
            else:
                url = "https://news.google.com/rss?hl=en-US&gl=US&ceid=US:en"
                xml = requests.get(url, timeout=10).text
                root = ElementTree.fromstring(xml)
                headlines = [item.findtext("title", "") for item in root.findall(".//item")[:5]]
            return "Top headlines: " + "; ".join(headlines) if headlines else "No headlines found."
        except Exception:
            return "I could not get the latest news right now."

    def system_status(self, topic: str) -> str:
        if topic == "battery":
            battery = psutil.sensors_battery()
            if not battery:
                return "Battery information is not available."
            charging = "charging" if battery.power_plugged else "not charging"
            return f"Battery is at {battery.percent:.0f} percent and {charging}."
        if topic == "cpu":
            return f"CPU usage is {psutil.cpu_percent(interval=0.5):.0f} percent."
        if topic == "ram":
            memory = psutil.virtual_memory()
            return f"RAM usage is {memory.percent:.0f} percent."
        return "I can report battery, CPU, or RAM status."

    def system_control(self, action: str) -> str:
        if action == "shutdown":
            subprocess.Popen(["shutdown", "/s", "/t", "5"])
            return "Shutting down in five seconds."
        if action == "restart":
            subprocess.Popen(["shutdown", "/r", "/t", "5"])
            return "Restarting in five seconds."
        if action == "sleep":
            ctypes.windll.PowrProf.SetSuspendState(False, True, True)
            return "Putting the computer to sleep."
        if action == "lock":
            ctypes.windll.user32.LockWorkStation()
            return "Locking the computer."
        return "Unknown system action."

    def volume_control(self, action: str) -> str:
        if action == "mute":
            pyautogui.press("volumemute")
            return "Toggled mute."
        if action == "up":
            pyautogui.press("volumeup", presses=5)
            return "Volume increased."
        if action == "down":
            pyautogui.press("volumedown", presses=5)
            return "Volume decreased."
        return "I can mute, unmute, raise, or lower volume."

    def brightness_control(self, direction: str) -> str:
        # Windows has no universal built-in brightness API. This PowerShell call
        # works on many laptops that expose WMI brightness methods.
        level = "80" if direction == "up" else "30"
        command = (
            "(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods)"
            f".WmiSetBrightness(1,{level})"
        )
        try:
            subprocess.run(["powershell", "-NoProfile", "-Command", command], check=True)
            return f"Brightness adjusted {direction}."
        except Exception:
            return "Brightness control is not available on this device."

    def open_folder(self, folder_name: str) -> str:
        path = WINDOWS_FOLDERS.get(folder_name)
        if not path:
            return f"I do not know the {folder_name} folder."
        os.startfile(path)
        return f"Opening {folder_name}."

    def create_folder(self, folder_name: str, parent: str = "desktop") -> str:
        base = Path(WINDOWS_FOLDERS.get(parent, WINDOWS_FOLDERS["desktop"]))
        target = base / folder_name
        target.mkdir(parents=True, exist_ok=True)
        return f"Created folder {target.name} on {parent}."

    def delete_folder(self, folder_name: str, parent: str = "desktop") -> str:
        base = Path(WINDOWS_FOLDERS.get(parent, WINDOWS_FOLDERS["desktop"]))
        target = base / folder_name
        if not target.exists() or not target.is_dir():
            return f"I could not find folder {folder_name} on {parent}."
        target.rmdir()
        return f"Deleted empty folder {folder_name}."

    def search_files(self, query: str) -> str:
        roots = [Path.home() / "Desktop", Path.home() / "Documents", Path.home() / "Downloads"]
        matches: list[str] = []
        for root in roots:
            if not root.exists():
                continue
            for path in root.rglob(f"*{query}*"):
                matches.append(str(path))
                if len(matches) >= 5:
                    break
        return "Found: " + "; ".join(matches) if matches else "No matching files found."

    def current_time(self) -> str:
        return datetime.now().strftime("The time is %I:%M %p.")

    def current_date(self) -> str:
        return datetime.now().strftime("Today is %A, %B %d, %Y.")
