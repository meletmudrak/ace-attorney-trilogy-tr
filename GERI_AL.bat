@echo off
if not exist "%~dp0kur.ps1" (echo Once ZIP dosyasini bir klasore cikar, sonra oradan calistir. & pause & exit /b 1)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0kur.ps1" -Geri %*
pause
