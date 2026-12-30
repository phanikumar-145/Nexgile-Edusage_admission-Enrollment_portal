@echo off
cd /d "%~dp0react-frontend"
if not exist node_modules call npm ci
npm run dev
pause
