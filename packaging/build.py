"""Builds the Player build installer for the system it runs on.

    python packaging/build.py --version 1.0.0

Needs (only on the build machine, never on the player's): uv (pip install uv), Node.js, and on Windows Inno Setup 6.
Output: dist/AIArcade-Setup-<version>.exe on Windows, dist/AIArcade-linux-<version>.tar.gz on Linux.
"""
import argparse
import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
OUT = DIST / "AIArcade"
WINDOWS = os.name == "nt"
SERVICES = ["gateway", "mystery", "kitchen", "quiz"]
EXTRA_PACKAGES = {"mystery": ["langchain-openai", "langchain-anthropic", "langchain-google-genai"]}
# Imported after each install, the way run_service.py starts the service, so a broken package fails the build
# instead of a player's game.
IMPORT_CHECKS = {
    "gateway": "fastapi, uvicorn, sqlalchemy, argon2, jwt, httpx, starlette.staticfiles",
    "mystery": "uvicorn, langgraph.graph, langgraph.checkpoint.sqlite, langchain.chat_models, langchain_openai",
    "kitchen": "uvicorn, litellm, crewai, crewai.flow.flow",
    "quiz": "uvicorn, litellm, google.adk.agents, google.adk.runners, google.adk.models.lite_llm",
}
SKIP = shutil.ignore_patterns(".venv", "__pycache__", "tests", "checkpoints", "*.db", "*.log", ".pytest_cache",
                              ".env", "cookies.txt")


def run(command, **options):
    print("+", " ".join(str(part) for part in command), flush=True)
    subprocess.run([str(part) for part in command], check=True, shell=WINDOWS and command[0] in ("npm", "npx"),
                   **options)


def portable_python():
    run(["uv", "python", "install", "3.12"])
    found = subprocess.run(["uv", "python", "find", "3.12", "--python-preference", "only-managed"],
                           capture_output=True, text=True, check=True).stdout.strip()
    executable = Path(found).resolve()
    return executable.parent if WINDOWS else executable.parent.parent


def bundled_python():
    return OUT / "python" / ("python.exe" if WINDOWS else "bin/python3")


def install_services(python):
    for service in SERVICES:
        code, site = OUT / "svc" / service / "code", OUT / "svc" / service / "site"
        shutil.copytree(ROOT / service, code, ignore=SKIP)
        run([python, "-m", "pip", "install", "--no-cache-dir", "--disable-pip-version-check",
             "--default-timeout=120", "--retries", "10", "--break-system-packages",
             "--target", site, "-r", ROOT / service / "requirements.txt", *EXTRA_PACKAGES.get(service, [])])
        check_imports(python, service, site, code)


def check_imports(python, service, site, code):
    script = f"import site, sys; site.addsitedir(sys.argv[1]); import {IMPORT_CHECKS[service]}; print('imports ok')"
    env = dict(os.environ, PYTHONNOUSERSITE="1", PYTHONPATH="", CREWAI_DISABLE_TELEMETRY="true",
               OTEL_SDK_DISABLED="true")
    run([python, "-c", script, site], cwd=code, env=env)


def build_web():
    web = ROOT / "web"
    run(["npm", "ci"], cwd=web)
    run(["npx", "nuxt", "generate"], cwd=web)
    shutil.copytree(web / ".output" / "public", OUT / "web")


def find_iscc():
    found = shutil.which("iscc")
    if found:
        return found
    for base in (os.environ.get("ProgramFiles(x86)", ""), os.environ.get("ProgramFiles", "")):
        candidate = Path(base) / "Inno Setup 6" / "ISCC.exe"
        if candidate.exists():
            return str(candidate)
    sys.exit("Inno Setup 6 is needed to make the Windows installer (https://jrsoftware.org/isinfo.php).")


def package(version):
    if WINDOWS:
        run([find_iscc(), f"/DAppVersion={version}", ROOT / "packaging" / "windows" / "arcade.iss"])
        return DIST / f"AIArcade-Setup-{version}.exe"
    archive = DIST / f"AIArcade-linux-{version}.tar.gz"
    with tarfile.open(archive, "w:gz") as tar:
        tar.add(OUT, arcname="AIArcade")
        tar.add(ROOT / "packaging" / "linux" / "install.sh", arcname="install.sh")
    return archive


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    version = args.version.lstrip("v")

    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir(parents=True)
    shutil.copytree(portable_python(), OUT / "python", symlinks=True)
    python = bundled_python()
    install_services(python)
    for folder in ("shared", "harness"):
        shutil.copytree(ROOT / folder, OUT / folder, ignore=SKIP)
    (OUT / "launcher").mkdir()
    for name in ("launcher.py", "web_server.py", "run_service.py"):
        shutil.copy2(ROOT / "packaging" / name, OUT / "launcher" / name)
    build_web()
    (OUT / "VERSION").write_text(version, encoding="utf-8")
    leftovers = [p for p in OUT.rglob("*")
                 if (p.name in (".env", "settings.json", "cookies.txt") or p.suffix == ".db")
                 and "site" not in p.relative_to(OUT).parts and "python" not in p.relative_to(OUT).parts]
    if leftovers:
        sys.exit(f"Refusing to package private files: {leftovers}")
    print("Built:", package(version))


if __name__ == "__main__":
    main()
