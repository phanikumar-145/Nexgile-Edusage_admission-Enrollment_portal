@echo off
setlocal
cd /d "%~dp0"
start "Nexgile EduSage - Backend" cmd.exe /k ""%~dp0start_backend.bat""
timeout /t 3 /nobreak >nul
start "Nexgile EduSage - React" cmd.exe /k ""%~dp0start_react.bat""
echo.
echo Starting services in separate windows.
echo React frontend: http://127.0.0.1:5173
echo Backend API:    http://127.0.0.1:8000
echo API docs:       http://127.0.0.1:8000/docs
