@echo off
chcp 65001 >nul
cd /d "%~dp0"

docker info >nul 2>&1
if errorlevel 1 goto nodocker

docker compose up -d --build
if errorlevel 1 goto error

docker compose exec spark python src/download.py
if errorlevel 1 goto error

docker compose exec spark python src/load.py
if errorlevel 1 goto error

docker compose exec spark python src/check.py
if errorlevel 1 goto error

start http://localhost:8888/lab/tree/show.ipynb
echo Готово
pause
exit /b 0

:nodocker
echo Сначала запустите Docker Desktop
pause
exit /b 1

:error
echo Ошибка. Запустите start.bat еще раз
pause
exit /b 1
