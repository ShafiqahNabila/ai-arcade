"""Starts one arcade service with its own packages folder (Player build only).

    python run_service.py <packages folder> uvicorn main:app --host 127.0.0.1 --port 8302
    python run_service.py <packages folder> path/to/web_server.py

Why this file exists: build.py installs each service's packages with `pip install --target`. Putting that folder on
PYTHONPATH is enough for most packages, but Python only runs a folder's .pth files when the folder is added with
site.addsitedir(). Some packages need their .pth file: on Windows, pywin32 (used by CrewAI through portalocker) uses
pywin32.pth to add its win32 folders and DLLs. Without it, `import pywintypes` fails and Fridge Wars cannot cook.
"""
import runpy
import site
import sys

if len(sys.argv) < 3:
    sys.exit("usage: run_service.py <packages folder> <module or script.py> [arguments...]")

site.addsitedir(sys.argv[1])
sys.argv = sys.argv[2:]
target = sys.argv[0]
if target.endswith(".py"):
    runpy.run_path(target, run_name="__main__")
else:
    runpy.run_module(target, run_name="__main__", alter_sys=True)
