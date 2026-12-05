@echo off
rem Collects everything SECURITY.md needs into docs\security\security_info.txt (no passwords, keys or cookies).
rem Run it while the arcade (scripts\start_all.bat) and Caddy (caddy run) are running.
cd /d "%~dp0.."
set OUT=docs\security\security_info.txt
if not exist docs\security mkdir docs\security

echo SECURITY INFO collected on %DATE% %TIME% > %OUT%

echo. >> %OUT%
echo ===== 1. curl -I http://arcade.localhost ===== >> %OUT%
curl -sI http://arcade.localhost >> %OUT% 2>&1

echo. >> %OUT%
echo ===== 2. curl -I https://arcade.localhost ===== >> %OUT%
curl -sI https://arcade.localhost >> %OUT% 2>&1

echo. >> %OUT%
echo ===== 3. gateway tests (response scan) ===== >> %OUT%
pushd gateway
.venv\Scripts\pytest -q tests 2>&1 | findstr /r /c:"passed" /c:"failed" /c:"error" >> ..\%OUT%
popd

echo. >> %OUT%
echo ===== 4. versions ===== >> %OUT%
caddy version >> %OUT% 2>&1
pushd web
call npm ls nuxt >> ..\%OUT% 2>&1
popd
for %%p in (fastapi starlette) do gateway\.venv\Scripts\pip show %%p 2>nul | findstr /b "Name Version" >> %OUT%
for %%p in (langchain langgraph langchain-openai) do mystery\.venv\Scripts\pip show %%p 2>nul | findstr /b "Name Version" >> %OUT%
for %%p in (crewai litellm) do kitchen\.venv\Scripts\pip show %%p 2>nul | findstr /b "Name Version" >> %OUT%
for %%p in (google-adk litellm) do quiz\.venv\Scripts\pip show %%p 2>nul | findstr /b "Name Version" >> %OUT%

echo. >> %OUT%
echo ===== 5. pip-audit per service ===== >> %OUT%
for %%s in (gateway mystery kitchen quiz) do (
  echo ----- %%s ----- >> %OUT%
  %%s\.venv\Scripts\pip install -q pip-audit >nul 2>&1
  %%s\.venv\Scripts\pip-audit >> %OUT% 2>&1
)

echo. >> %OUT%
echo ===== 6. npm audit ===== >> %OUT%
pushd web
call npm audit >> ..\%OUT% 2>&1
popd

echo Done. Open %OUT%, check it, and paste its contents to Claude.