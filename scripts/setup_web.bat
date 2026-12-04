@echo off
rem Installs the Nuxt 4 web app's packages (needs Node.js 20 or newer).
pushd "%~dp0..\web"
node --version || (echo Node.js is not installed. Get the LTS version from nodejs.org & popd & exit /b 1)
call npm install || (echo npm install failed & popd & exit /b 1)
popd
echo Done. Next: scripts\start_all.bat, then open http://localhost:3100
