@echo off
cd /d "%~dp0.."
start "mystery 8301" cmd /k "cd mystery && set SERVICE_NAME=mystery&& set PYTHONPATH=..\shared;..\harness;.&& .venv\Scripts\uvicorn main:app --host 127.0.0.1 --port 8301"
start "kitchen 8302" cmd /k "cd kitchen && set SERVICE_NAME=kitchen&& set PYTHONPATH=..\shared;..\harness;.&& .venv\Scripts\uvicorn main:app --host 127.0.0.1 --port 8302"
start "quiz 8303" cmd /k "cd quiz && set SERVICE_NAME=quiz&& set PYTHONPATH=..\shared;..\harness;.&& .venv\Scripts\uvicorn main:app --host 127.0.0.1 --port 8303"
start "gateway 8300" cmd /k "cd gateway && set SERVICE_NAME=gateway&& set PYTHONPATH=..\shared;..\harness;.&& .venv\Scripts\uvicorn main:app --host 127.0.0.1 --port 8300"
start "web 3100" cmd /k "cd web && set GATEWAY_URL=http://127.0.0.1:8300&& npm run dev"
echo Started 5 windows.
echo   Health check: http://127.0.0.1:8300/api/health
echo   Play:         http://localhost:3100  (the web window needs about 20 seconds the first time)
