"""AI Arcade launcher (Player build).

Runs with the Python bundled in the installer. Standard library only.
First run: a window asks for the model key (with a Test key button) and optional email settings.
Then it starts the four services and the web server on 127.0.0.1, opens the browser, and stops everything when its
window is closed. Settings and data live in the player's own folder, never in the install folder.
"""
import json
import os
import secrets
import socket
import subprocess
import sys
import threading
import time
import tkinter as tk
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path
from tkinter import messagebox, ttk

APP = Path(__file__).resolve().parent.parent
WINDOWS = os.name == "nt"
PYTHON = Path(sys.executable)
CHILD_PYTHON = PYTHON.with_name("python.exe") if WINDOWS and PYTHON.name.lower() == "pythonw.exe" else PYTHON
NO_WINDOW = 0x08000000 if WINDOWS else 0
PORTS = {"mystery": 8301, "kitchen": 8302, "quiz": 8303, "gateway": 8300, "web": 3100}
URL = "http://localhost:3100"
PROVIDERS = ["openai", "anthropic", "gemini", "fake"]
DEFAULT_MODELS = {"openai": "gpt-6-luna", "anthropic": "claude-haiku-5-5", "gemini": "", "fake": "fake"}
START_TIMEOUT = 180


def data_folder():
    if WINDOWS:
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming")) / "AIArcade"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")) / "ai-arcade"
    (base / "logs").mkdir(parents=True, exist_ok=True)
    return base


DATA = data_folder()
SETTINGS_FILE = DATA / "settings.json"


def load_settings():
    try:
        return json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_settings(settings):
    settings.setdefault("jwt_secret", secrets.token_urlsafe(48))
    settings.setdefault("internal_secret", secrets.token_urlsafe(32))
    SETTINGS_FILE.write_text(json.dumps(settings, indent=2), encoding="utf-8")
    if not WINDOWS:
        os.chmod(SETTINGS_FILE, 0o600)


def needs_setup(settings):
    provider = settings.get("provider")
    if provider == "fake":
        return False
    return not (provider and settings.get("model") and settings.get("api_key"))


def http_status(url, headers):
    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=15) as reply:
            return reply.status
    except urllib.error.HTTPError as error:
        return error.code


def test_key(provider, model, key):
    if provider == "fake":
        return True, "The practice model needs no key."
    if not key:
        return False, "Paste your API key first."
    try:
        if provider == "openai":
            status = http_status(f"https://api.openai.com/v1/models/{model}", {"Authorization": f"Bearer {key}"})
        elif provider == "anthropic":
            status = http_status("https://api.anthropic.com/v1/models",
                                 {"x-api-key": key, "anthropic-version": "2023-06-01"})
        else:
            status = http_status("https://generativelanguage.googleapis.com/v1beta/models", {"x-goog-api-key": key})
    except (urllib.error.URLError, TimeoutError, OSError):
        return False, "Could not reach the provider. Check your internet connection."
    if status == 200:
        return True, "The key works."
    if status in (401, 403):
        return False, "The provider rejected this key."
    if status == 404:
        return False, f"The key works, but the model '{model}' was not found."
    if status == 429:
        return False, "The key works, but the account has no credit or is rate limited."
    return False, f"The provider answered with status {status}."


class SettingsWindow(tk.Toplevel):
    def __init__(self, master, settings, on_save, first_run):
        super().__init__(master)
        self.title("AI Arcade - Settings" if not first_run else "AI Arcade - First run")
        self.resizable(False, False)
        self.settings, self.on_save = dict(settings), on_save
        self.grab_set()
        frame = ttk.Frame(self, padding=16)
        frame.grid()
        row = 0
        intro = ("Welcome! The games need a model API key from a provider such as OpenAI.\n"
                 "It is saved only on this computer, in your own settings file.") if first_run else \
            "Change the model or email settings. The arcade restarts after saving."
        ttk.Label(frame, text=intro, wraplength=440, justify="left").grid(row=row, column=0, columnspan=3, sticky="w",
                                                                           pady=(0, 10))
        row += 1
        self.provider = tk.StringVar(value=settings.get("provider", "openai"))
        self.model = tk.StringVar(value=settings.get("model", DEFAULT_MODELS["openai"]))
        self.key = tk.StringVar(value=settings.get("api_key", ""))
        self.effort = tk.StringVar(value=settings.get("reasoning_effort", "low"))
        self.temperature = tk.BooleanVar(value=settings.get("send_temperature", False))
        self.smtp_host = tk.StringVar(value=settings.get("smtp_host", ""))
        self.smtp_port = tk.StringVar(value=settings.get("smtp_port", "587"))
        self.smtp_user = tk.StringVar(value=settings.get("smtp_user", ""))
        self.smtp_password = tk.StringVar(value=settings.get("smtp_password", ""))
        self.result = tk.StringVar(value="")

        def field(label, widget):
            nonlocal row
            ttk.Label(frame, text=label).grid(row=row, column=0, sticky="w", pady=3)
            widget.grid(row=row, column=1, columnspan=2, sticky="we", pady=3)
            row += 1

        provider_box = ttk.Combobox(frame, textvariable=self.provider, values=PROVIDERS, state="readonly", width=38)
        provider_box.bind("<<ComboboxSelected>>", self.provider_changed)
        field("Provider", provider_box)
        field("Model", ttk.Entry(frame, textvariable=self.model, width=40))
        field("API key (required)", ttk.Entry(frame, textvariable=self.key, show="*", width=40))
        field("Reasoning effort", ttk.Combobox(frame, textvariable=self.effort, values=["", "none", "low", "medium"],
                                               state="readonly", width=38))
        field("Send temperature", ttk.Checkbutton(frame, variable=self.temperature,
                                                  text="Tick only for models that accept a temperature"))
        ttk.Button(frame, text="Test key", command=self.test).grid(row=row, column=1, sticky="w", pady=6)
        ttk.Label(frame, textvariable=self.result, wraplength=300).grid(row=row, column=2, sticky="w")
        row += 1
        ttk.Separator(frame).grid(row=row, column=0, columnspan=3, sticky="we", pady=8)
        row += 1
        ttk.Label(frame, text="Optional: email for 'Forgot password' (for Gmail use smtp.gmail.com, port 587 "
                              "and an app password). Leave empty to switch password reset off.",
                  wraplength=440, justify="left").grid(row=row, column=0, columnspan=3, sticky="w")
        row += 1
        field("SMTP server", ttk.Entry(frame, textvariable=self.smtp_host, width=40))
        field("SMTP port", ttk.Entry(frame, textvariable=self.smtp_port, width=40))
        field("Email address", ttk.Entry(frame, textvariable=self.smtp_user, width=40))
        field("App password", ttk.Entry(frame, textvariable=self.smtp_password, show="*", width=40))
        buttons = ttk.Frame(frame)
        buttons.grid(row=row, column=0, columnspan=3, sticky="e", pady=(12, 0))
        ttk.Button(buttons, text="Save and start", command=self.save).pack(side="right")
        ttk.Button(buttons, text="Cancel", command=self.destroy).pack(side="right", padx=6)

    def provider_changed(self, _event=None):
        self.model.set(DEFAULT_MODELS.get(self.provider.get(), ""))

    def test(self):
        self.result.set("Testing...")
        provider, model, key = self.provider.get(), self.model.get().strip(), self.key.get().strip()

        def work():
            ok, message = test_key(provider, model, key)
            self.after(0, lambda: self.result.set(("OK: " if ok else "Problem: ") + message))
        threading.Thread(target=work, daemon=True).start()

    def save(self):
        provider, model, key = self.provider.get(), self.model.get().strip(), self.key.get().strip()
        if provider != "fake" and (not model or not key):
            messagebox.showerror("AI Arcade", "Please fill in the model and the API key.", parent=self)
            return
        self.settings.update(provider=provider, model=model, api_key=key, reasoning_effort=self.effort.get(),
                             send_temperature=self.temperature.get(), smtp_host=self.smtp_host.get().strip(),
                             smtp_port=self.smtp_port.get().strip() or "587", smtp_user=self.smtp_user.get().strip(),
                             smtp_password=self.smtp_password.get().strip())
        save_settings(self.settings)
        self.destroy()
        self.on_save(self.settings)


def port_free(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        return probe.connect_ex(("127.0.0.1", port)) != 0


def service_env(settings):
    keep = {k: v for k, v in os.environ.items()
            if not k.startswith(("LLM_", "OPENAI_", "ANTHROPIC_", "GEMINI_", "GOOGLE_API", "SMTP_", "PYTHON"))}
    smtp_user = settings.get("smtp_user", "")
    keep.update({
        "LLM_PROVIDER": settings.get("provider", "fake"),
        "LLM_MODEL": settings.get("model", "fake") or "fake",
        "LLM_API_KEY": settings.get("api_key", ""),
        "LLM_SEND_TEMPERATURE": "true" if settings.get("send_temperature") else "false",
        "LLM_REASONING_EFFORT": settings.get("reasoning_effort", ""),
        "JWT_SECRET": settings["jwt_secret"],
        "INTERNAL_SECRET": settings["internal_secret"],
        "DATABASE_URL": "sqlite:///" + (DATA / "arcade.db").as_posix(),
        "REDIS_URL": "",
        "MYSTERY_DB": str(DATA / "mystery.db"),
        "COOKIE_SECURE": "false",
        "SITE_URL": URL,
        "SMTP_HOST": settings.get("smtp_host", ""),
        "SMTP_PORT": settings.get("smtp_port", "587"),
        "SMTP_USER": smtp_user,
        "SMTP_PASSWORD": settings.get("smtp_password", ""),
        "MAIL_FROM": smtp_user or "arcade@localhost",
        "LOG_DIR": str(DATA / "logs"),
        "LOG_LEVEL": "INFO",
        "GATEWAY_URL": "http://127.0.0.1:8300",
        "WEB_DIR": str(APP / "web"),
        "PYTHONNOUSERSITE": "1",
        "PYTHONIOENCODING": "utf-8",
        "CREWAI_DISABLE_TELEMETRY": "true",
        "OTEL_SDK_DISABLED": "true",
    })
    return keep


def start_process(name, env):
    if name == "web":
        site, cwd = APP / "svc" / "gateway" / "site", APP
        command = [str(CHILD_PYTHON), str(APP / "launcher" / "run_service.py"), str(site),
                   str(APP / "launcher" / "web_server.py")]
        paths = [site]
    else:
        site, cwd = APP / "svc" / name / "site", APP / "svc" / name / "code"
        command = [str(CHILD_PYTHON), str(APP / "launcher" / "run_service.py"), str(site),
                   "uvicorn", "main:app", "--host", "127.0.0.1", "--port", str(PORTS[name])]
        paths = [site, APP / "shared", APP / "harness", cwd]
    log = open(DATA / "logs" / f"{name}.out.log", "a", encoding="utf-8")
    child_env = dict(env, PYTHONPATH=os.pathsep.join(str(p) for p in paths), SERVICE_NAME=name)
    return subprocess.Popen(command, cwd=cwd, env=child_env, stdout=log, stderr=subprocess.STDOUT,
                            creationflags=NO_WINDOW)


def wait_until_up(url, processes, deadline):
    while time.time() < deadline:
        for name, process in processes.items():
            if process.poll() is not None:
                raise RuntimeError(f"The {name} service stopped while starting. "
                                   f"Details: {DATA / 'logs' / (name + '.out.log')}")
        try:
            with urllib.request.urlopen(url, timeout=3) as reply:
                if reply.status == 200:
                    return
        except (urllib.error.URLError, OSError):
            pass
        time.sleep(1)
    raise RuntimeError("The arcade took too long to start. Please try again.")


class Launcher:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("AI Arcade")
        self.root.resizable(False, False)
        self.processes = {}
        self.settings = load_settings()
        frame = ttk.Frame(self.root, padding=18)
        frame.grid()
        ttk.Label(frame, text="AI Arcade", font=("Segoe UI", 16, "bold")).grid(row=0, column=0, columnspan=3,
                                                                              sticky="w")
        self.status = tk.StringVar(value="Getting ready...")
        ttk.Label(frame, textvariable=self.status, wraplength=420, justify="left").grid(row=1, column=0, columnspan=3,
                                                                                       sticky="w", pady=10)
        self.open_button = ttk.Button(frame, text="Open AI Arcade", command=lambda: webbrowser.open(URL),
                                      state="disabled")
        self.open_button.grid(row=2, column=0, sticky="w")
        ttk.Button(frame, text="Settings...", command=self.open_settings).grid(row=2, column=1, padx=8)
        ttk.Button(frame, text="Stop and quit", command=self.quit).grid(row=2, column=2)
        ttk.Label(frame, text="Closing this window stops the games.", foreground="#666").grid(
            row=3, column=0, columnspan=3, sticky="w", pady=(10, 0))
        self.root.protocol("WM_DELETE_WINDOW", self.quit)
        self.root.after(100, self.begin)

    def begin(self):
        if needs_setup(self.settings):
            SettingsWindow(self.root, self.settings, self.saved, first_run=True)
        else:
            if "jwt_secret" not in self.settings:
                save_settings(self.settings)
            self.start_all()

    def open_settings(self):
        SettingsWindow(self.root, self.settings, self.saved, first_run=False)

    def saved(self, settings):
        self.settings = settings
        self.stop_all()
        self.start_all()

    def start_all(self):
        self.open_button.configure(state="disabled")
        self.status.set("Starting the games. The first start can take a minute...")
        threading.Thread(target=self._start_worker, daemon=True).start()

    def _start_worker(self):
        try:
            busy = [f"{name} ({port})" for name, port in PORTS.items() if not port_free(port)]
            if busy:
                raise RuntimeError("These ports are used by another program: " + ", ".join(busy) +
                                   ". Close it, or close another copy of AI Arcade, and try again.")
            env = service_env(self.settings)
            for name in ("mystery", "kitchen", "quiz", "gateway", "web"):
                self.processes[name] = start_process(name, env)
            deadline = time.time() + START_TIMEOUT
            wait_until_up("http://127.0.0.1:8300/api/health", self.processes, deadline)
            wait_until_up("http://127.0.0.1:3100/", self.processes, deadline)
        except Exception as error:
            message = str(error)
            self.root.after(0, lambda: self.failed(message))
            return
        self.root.after(0, self.ready)

    def ready(self):
        self.status.set(f"AI Arcade is running at {URL}\nYour data: {DATA}")
        self.open_button.configure(state="normal")
        webbrowser.open(URL)

    def failed(self, message):
        self.stop_all()
        self.status.set("Could not start: " + message)
        messagebox.showerror("AI Arcade", message, parent=self.root)

    def stop_all(self):
        for process in self.processes.values():
            if process.poll() is None:
                process.terminate()
        for process in self.processes.values():
            try:
                process.wait(timeout=8)
            except subprocess.TimeoutExpired:
                process.kill()
        self.processes = {}

    def quit(self):
        self.status.set("Stopping...")
        self.root.update_idletasks()
        self.stop_all()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    Launcher().run()
