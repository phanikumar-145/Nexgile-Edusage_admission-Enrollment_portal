@echo off
cd /d "%~dp0angular-frontend"
if not exist node_modules call npm ci
npm start
pause
