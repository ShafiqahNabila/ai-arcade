@echo off
cd /d "%~dp0.."
for %%s in (mystery kitchen quiz) do (
  echo ===== %%s =====
  pushd %%s
  .venv\Scripts\pytest -q
  popd
)
echo ===== gateway + harness =====
pushd gateway
.venv\Scripts\pytest -q tests ..\harness\tests
popd
