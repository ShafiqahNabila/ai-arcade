@echo off
rem Builds one virtual environment per service, using the Python that is active now (for example: conda activate genai).
cd /d "%~dp0.."
python -c "import sys; assert sys.version_info >= (3, 11), 'Python 3.11 or newer is needed'" || exit /b 1
for %%s in (gateway mystery kitchen quiz) do (
  echo ===== %%s =====
  if not exist %%s\.venv python -m venv %%s\.venv
  %%s\.venv\Scripts\python -m pip install --upgrade pip
  pushd %%s
  .venv\Scripts\pip install -r requirements.txt || (popd & echo Install failed for %%s & exit /b 1)
  popd
)
if not exist .env copy .env.example .env && echo Created .env from .env.example. Fill it in.
echo Done. Next: scripts\test_all.bat
