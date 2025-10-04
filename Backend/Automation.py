from importlib import util as _import_util, import_module as _import_module

# Optional: AppOpener
_appopener = _import_util.find_spec("AppOpener")
if _appopener is not None:
    AppOpener = _import_module("AppOpener")
    close = getattr(AppOpener, "close", None)
    appopen = getattr(AppOpener, "open", None)
else:
    close = None
    appopen = None

# Optional: dotenv
_dotenv = _import_util.find_spec("dotenv")
if _dotenv is not None:
    dotenv_values = _import_module("dotenv").dotenv_values
else:
    def dotenv_values(_):
        return {}

try:
    from rich import print  # type: ignore
except Exception:
    from builtins import print

_groq = _import_util.find_spec("groq")
if _groq is not None:
    Groq = _import_module("groq").Groq
else:
    Groq = None
import webbrowser
try:
    import pywhatkit as _pywhatkit  # type: ignore
except Exception:
    _pywhatkit = None
import subprocess
_keyboard = _import_util.find_spec("keyboard")
if _keyboard is not None:
    keyboard = _import_module("keyboard")
    KEYBOARD_AVAILABLE = True
else:
    class _NoKeyboard:
        def press_and_release(self, *_args, **_kwargs):
            return None
    keyboard = _NoKeyboard()
    KEYBOARD_AVAILABLE = False
import asyncio
import os
import platform
from urllib.parse import quote
import re
import ctypes

env_vars = dotenv_values(".env")
GroqAPIKey = env_vars.get("GroqAPIKey")

# Initialize Groq client only if API key exists
client = None
if GroqAPIKey and Groq is not None:
    client = Groq(api_key=GroqAPIKey)

messages = []
SystemChatBot = [{"role": "system", "content": f"Hello, I am {os.environ.get('USERNAME', 'User')}, a content writer. You have to write content like letters, codes, applications, essays, notes, songs, poems, etc."}]


def GoogleSearch(topic):
    try:
        url = f"https://www.google.com/search?q={quote(topic)}"
        return _open_url(url)
    except Exception as e:
        print(f"Error opening Google search: {e}")
        return False


def Content(topic):
    def OpenNotepad(file):
        # Try multiple Windows-safe strategies
        try:
            # 1) os.startfile
            os.startfile(file)  # type: ignore[attr-defined]
            return True
        except Exception:
            pass
        try:
            # 2) notepad.exe direct
            subprocess.Popen(["notepad.exe", file])
            return True
        except Exception:
            pass
        try:
            # 3) cmd start
            subprocess.Popen(f'start "" "{file}"', shell=True)
            return True
        except Exception as e:
            print(f"Error opening notepad: {e}")
            return False

    def ContentWriterAI(prompt):
        # Prefer Groq if configured
        if client is not None:
            try:
                messages.append({"role": "user", "content": f"{prompt}"})
                completion = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=SystemChatBot + messages,
                    max_tokens=1200,
                    temperature=0.6,
                    top_p=0.9,
                    stream=True,
                )
                answer = ""
                for chunk in completion:
                    if chunk.choices and chunk.choices[0].delta and chunk.choices[0].delta.content:
                        answer += chunk.choices[0].delta.content
                answer = answer.replace("</s>", "")
                messages.append({"role": "assistant", "content": answer})
                return answer
            except Exception as e:
                print(f"Groq content error: {e}")
        # Local fallback template
        title = prompt.strip().capitalize() or "Generated Content"
        outline = [
            f"Title: {title}",
            "Introduction:",
            "- Brief context and objective.",
            "Main Points:",
            "- Point 1 with explanation.",
            "- Point 2 with explanation.",
            "- Point 3 with explanation.",
            "Conclusion:",
            "- Key takeaway and next steps.",
        ]
        return "\n".join(outline)

    # Normalize content topic: remove leading keyword if present
    normalized = topic.strip()
    if normalized.lower().startswith("content "):
        normalized = normalized[len("content "):].strip()
    if not normalized:
        normalized = topic.strip()
    content_by_ai = ContentWriterAI(normalized)

    # Create Data directory if it doesn't exist
    data_dir = "Data"
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
        print(f"Created directory: {data_dir}")

    filename_base = normalized.lower().replace(' ', '_')[:64] or 'content'
    filepath = os.path.join(data_dir, f"{filename_base}.txt")
    try:
        with open(filepath, "w", encoding="utf-8") as file:
            file.write(content_by_ai)
        print(f"Content written to: {filepath}")
        OpenNotepad(filepath)
        return True
    except Exception as e:
        print(f"Error writing content to file: {e}")
        return False


def YouTubeSearch(topic):
    url = f"https://www.youtube.com/results?search_query={quote(topic)}"
    return _open_url(url)


def PlayYoutube(query):
    try:
        if _pywhatkit is not None:
            _pywhatkit.playonyt(query)
            return True
        url = f"https://www.youtube.com/results?search_query={quote(query)}"
        return _open_url(url)
    except Exception as e:
        print(f"Error opening YouTube: {e}")
        return False


def _open_url(url: str) -> bool:
    try:
        if platform.system() == "Windows":
            try:
                os.startfile(url)  # type: ignore[attr-defined]
                return True
            except Exception:
                pass
            # Fallback 1: cmd start default handler
            try:
                subprocess.Popen(["cmd", "/c", "start", "", url], shell=False)
                return True
            except Exception:
                pass
            # Fallback 2: force Edge protocol
            try:
                subprocess.Popen(f'start "" "microsoft-edge:{url}"', shell=True)
                return True
            except Exception:
                pass
            # Fallback 3: webbrowser
            try:
                try:
                    wb = webbrowser.get("windows-default")
                except Exception:
                    wb = webbrowser
                if wb.open(url, new=2):
                    return True
            except Exception as e2:
                print(f"Failed to open via webbrowser: {e2}")
            print(f"Failed to open URL on Windows using all methods: {url}")
            return False
        else:
            return webbrowser.open(url, new=2)
    except Exception as e:
        print(f"Failed to open URL {url}: {e}")
        return False


def OpenApp(app):
    normalized = app.strip().lower()
    # Remove common filler words
    for filler in ["app", "application", "website", "site", "on web", "in web", "in browser"]:
        normalized = normalized.replace(filler, "").strip()
    # Remove trailing punctuation/symbols that can break matches
    normalized = re.sub(r"[^a-z0-9./ _-]+", "", normalized)
    collapsed = normalized.replace(" ", "")

    # Known Windows protocol handlers and app name mappings
    windows_protocols = {
        "settings": "ms-settings:",
        "system settings": "ms-settings:",
        "windows settings": "ms-settings:",
        "camera": "microsoft.windows.camera:",
    }

    app_exec_map = {
        # Browsers
        "chrome": "chrome",
        "googlechrome": "chrome",
        "google chrome": "chrome",
        "edge": "msedge",
        "microsoftedge": "msedge",
        "microsoft edge": "msedge",
        "firefox": "firefox",
        "brave": "brave",
        "opera": "opera",
        # Common Windows apps
        "notepad": "notepad",
        "calculator": "calc",
        "calc": "calc",
        "paint": "mspaint",
        "wordpad": "write",
        # Messaging apps (if installed)
        "whatsapp": "whatsapp",
        "telegram": "telegram",
        "teams": "teams",
        "slack": "slack",
    }

    # Prefer native first: protocols → AppOpener → direct start
    # 1) Windows protocol handlers
    proto = windows_protocols.get(normalized) or windows_protocols.get(collapsed)
    if proto:
        try:
            # Try startfile for URI protocol
            try:
                os.startfile(proto)  # type: ignore[attr-defined]
                return True
            except Exception:
                pass
            # Fallback to cmd start
            subprocess.Popen(["cmd", "/c", "start", "", proto], shell=False)
            return True
        except Exception:
            pass

    # 2) AppOpener native open
    if appopen is not None:
        try:
            appopen(normalized or app, match_closest=True, output=True, throw_error=True)
            return True
        except Exception:
            pass

    # 3) Direct start of known executables
    exe_key = app_exec_map.get(normalized) or app_exec_map.get(collapsed)
    if exe_key:
        try:
            # Use cmd start without .exe to let Windows resolve
            subprocess.Popen(["cmd", "/c", "start", "", exe_key], shell=False)
            return True
        except Exception:
            pass

    # Web services (fallback if native not available)
    site_map = {
        "instagram": "https://www.instagram.com/",
        "facebook": "https://www.facebook.com/",
        "twitter": "https://twitter.com/",
        "x": "https://twitter.com/",
        "youtube": "https://www.youtube.com/",
        "gmail": "https://mail.google.com/",
        "google": "https://www.google.com/",
        "whatsapp": "https://web.whatsapp.com/",
        "telegram": "https://web.telegram.org/",
        "reddit": "https://www.reddit.com/",
        "linkedin": "https://www.linkedin.com/",
        "github": "https://github.com/",
        "tiktok": "https://www.tiktok.com/",
        "snapchat": "https://web.snapchat.com/",
        "pinterest": "https://www.pinterest.com/",
    }

    # Common aliases/misspellings mapped to canonical keys
    alias_map = {
        "insta": "instagram",
        "ig": "instagram",
        "nstagram": "instagram",
        "fb": "facebook",
        "you tube": "youtube",
        "yt": "youtube",
        "x.com": "x",
        "gh": "github",
        "lnkd": "linkedin",
    }

    # Resolve alias
    for alias, canonical in alias_map.items():
        if alias in normalized or alias.replace(" ", "") in collapsed:
            url = site_map.get(canonical)
            if url:
                return _open_url(url)

    for key, url in site_map.items():
        if key in normalized or key.replace(" ", "") in collapsed:
            return _open_url(url)

    # Direct domain like facebook.com
    if "." in normalized and " " not in normalized:
        prefix = "https://" if not normalized.startswith(("http://", "https://")) else ""
        return _open_url(prefix + normalized)

    # Fallback: Google search
    url = f"https://www.google.com/search?q={quote(app)}"
    if _open_url(url):
        return True
    return False


def CloseApp(app):
    name = app.lower().strip()
    # If user wants to close browser or a web site, close major browsers
    browser_procs = [
        ("chrome", "chrome.exe"),
        ("edge", "msedge.exe"),
        ("firefox", "firefox.exe"),
        ("brave", "brave.exe"),
        ("opera", "opera.exe"),
    ]

    # If any known site keyword present or mentions 'browser', close browsers
    known_sites = [
        "instagram", "facebook", "twitter", "x", "youtube", "gmail", "google",
        "whatsapp", "telegram", "reddit", "linkedin", "github", "tiktok", "snapchat", "pinterest",
    ]

    if name in ("browser", "browsers") or any(s in name for s in known_sites):
        closed_any = False
        for _label, proc in browser_procs:
            try:
                subprocess.run(["taskkill", "/f", "/im", proc], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                closed_any = True
            except Exception:
                pass
        if closed_any:
            print("Closed browser processes")
            return True

    # Fallback to AppOpener if available for native apps
    try:
        if close is not None:
            close(app, match_closest=True, output=True, throw_error=True)
            print(f"Closed {app} using AppOpener")
            return True
    except Exception as e:
        print(f"Error closing via AppOpener: {e}")

    # Specific direct process kill when explicitly mentioned
    for label, proc in browser_procs:
        if label in name or proc in name:
            try:
                subprocess.run(["taskkill", "/f", "/im", proc], check=False)
                return True
            except Exception as e:
                print(f"Failed to kill {proc}: {e}")
                return False

    print(f"No matching app to close for: {app}")
    return False


def System(command):
    # Windows virtual key codes for volume control
    VK_VOLUME_MUTE = 0xAD
    VK_VOLUME_DOWN = 0xAE
    VK_VOLUME_UP = 0xAF

    def _press_vk(vk_code: int) -> bool:
        try:
            if platform.system() != "Windows":
                return False
            user32 = ctypes.WinDLL('user32', use_last_error=True)
            KEYEVENTF_EXTENDEDKEY = 0x0001
            KEYEVENTF_KEYUP = 0x0002
            user32.keybd_event(vk_code, 0, KEYEVENTF_EXTENDEDKEY, 0)
            user32.keybd_event(vk_code, 0, KEYEVENTF_EXTENDEDKEY | KEYEVENTF_KEYUP, 0)
            return True
        except Exception as _e:
            return False
    def mute():
        # Toggle mute using both methods
        if KEYBOARD_AVAILABLE:
            try:
                keyboard.press_and_release("volume mute")
            except Exception:
                pass
        _press_vk(VK_VOLUME_MUTE)
        return True

    def unmute():
        # Toggle mute off by sending mute key and a nudge up/down
        if KEYBOARD_AVAILABLE:
            try:
                keyboard.press_and_release("volume mute")
            except Exception:
                pass
        _press_vk(VK_VOLUME_MUTE)
        # Nudge to ensure audio pipeline updates
        if KEYBOARD_AVAILABLE:
            try:
                keyboard.press_and_release("volume up")
                keyboard.press_and_release("volume down")
            except Exception:
                pass
        _press_vk(VK_VOLUME_UP)
        _press_vk(VK_VOLUME_DOWN)
        return True

    def volume_up():
        # Send multiple steps to make change noticeable
        steps = 3
        if KEYBOARD_AVAILABLE:
            try:
                for _ in range(steps):
                    keyboard.press_and_release("volume up")
            except Exception:
                pass
        for _ in range(steps):
            _press_vk(VK_VOLUME_UP)
        return True

    def volume_down():
        steps = 3
        if KEYBOARD_AVAILABLE:
            try:
                for _ in range(steps):
                    keyboard.press_and_release("volume down")
            except Exception:
                pass
        for _ in range(steps):
            _press_vk(VK_VOLUME_DOWN)
        return True

    try:
        c = (command or "").strip().lower()
        # Normalize common synonyms
        if c in ("increase volume", "volume up", "+volume", "raise volume", "turn up volume", "volume+", "inc volume"):
            c = "volume up"
        elif c in ("decrease volume", "volume down", "-volume", "lower volume", "turn down volume", "volume-", "dec volume"):
            c = "volume down"
        elif c in ("mute", "mute volume", "silence"):
            c = "mute"
        elif c in ("unmute", "unmute volume", "sound on"):
            c = "unmute"

        if c == "mute":
            if not mute():
                return False
        elif c == "unmute":
            if not unmute():
                return False
        elif c == "volume up":
            if not volume_up():
                return False
        elif c == "volume down":
            if not volume_down():
                return False
        elif c in ("shutdown", "restart", "sleep", "lock", "logoff"):
            system_name = platform.system()
            try:
                if system_name == "Windows":
                    if c == "shutdown":
                        subprocess.run(["shutdown", "/s", "/t", "0"], check=False)
                    elif c == "restart":
                        subprocess.run(["shutdown", "/r", "/t", "0"], check=False)
                    elif c == "sleep":
                        subprocess.run(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"], check=False)
                    elif c == "lock":
                        subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"], check=False)
                    elif c == "logoff":
                        subprocess.run(["shutdown", "/l"], check=False)
                    print(f"Executed system command: {c}")
                    return True
                else:
                    print(f"System command '{c}' not implemented for {system_name}.")
                    return False
            except Exception as sys_e:
                print(f"Error executing system-level command {c}: {sys_e}")
                return False
        else:
            print(f"Unknown system command: {c}")
            return False
        if KEYBOARD_AVAILABLE:
            print(f"Executed system command: {c}")
            return True
        else:
            print("Keyboard module not available; cannot execute system key events.")
            return False
    except Exception as e:
        print(f"Error executing system command {command}: {e}")
        return False


async def TranslateAndExecute(commands: list[str]):
    funcs = []

    for command in commands:
        if command is None:
            continue
        command = command.strip()
        if not command:
            continue
        print(f"Processing command: {command}")
        cmd_lower = command.lower()

        if cmd_lower.startswith("open "):
            app_name = command[len("open "):].strip()
            fun = asyncio.to_thread(OpenApp, app_name)
            funcs.append(fun)
        elif cmd_lower.startswith("close "):
            app_name = command[len("close "):].strip()
            fun = asyncio.to_thread(CloseApp, app_name)
            funcs.append(fun)
        elif cmd_lower.startswith("play "):
            query = command[len("play "):].strip()
            fun = asyncio.to_thread(PlayYoutube, query)
            funcs.append(fun)
        elif cmd_lower.startswith("content "):
            topic = command[len("content "):].strip()
            fun = asyncio.to_thread(Content, topic)
            funcs.append(fun)
        elif cmd_lower.startswith("google search "):
            query = command[len("google search "):].strip()
            fun = asyncio.to_thread(GoogleSearch, query)
            funcs.append(fun)
        elif cmd_lower.startswith("youtube search "):
            query = command[len("youtube search "):].strip()
            fun = asyncio.to_thread(YouTubeSearch, query)
            funcs.append(fun)
        elif cmd_lower.startswith("system "):
            sys_command = command[len("system "):].strip().lower()
            fun = asyncio.to_thread(System, sys_command)
            funcs.append(fun)
        else:
            # Heuristic detection for content requests
            if re.match(r"^(write|draft|compose|make|create)\b", cmd_lower):
                fun = asyncio.to_thread(Content, command)
                funcs.append(fun)
            elif any(kw in cmd_lower for kw in ["application for", "email to", "essay on", "letter to", "code for", "function for", "content for", "write a "]):
                fun = asyncio.to_thread(Content, command)
                funcs.append(fun)
            else:
                print(f"No function found for command: {command}")

    if funcs:
    
        results = await asyncio.gather(*funcs, return_exceptions=True)
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                print(f"Command {i+1} failed with exception: {result}")
            else:
                print(f"Command {i+1} result: {result}")
            yield result
    else:
        print("No valid commands to execute")


async def Automation(commands: list[str]):
    print(f"Starting automation with commands: {commands}")
    results = []
    async for result in TranslateAndExecute(commands):
        results.append(result)
    print(f"Automation completed. Results: {results}")
    return True


if __name__ == "__main__":
         import asyncio
#
#     test_commands = [
#         "system mute",
#         "system volume up to 50",
#         "system volume down to 20",
#         "system volume up to 100",
#         "system volume down to 0",
#         
#         "system unmute"
#     ]
#     asyncio.run(Automation(test_commands))


