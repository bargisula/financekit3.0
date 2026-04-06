chcp 65001 > nul
@echo off
title FinanceKit 3.0 - Full Stack Starter
setlocal enabledelayedexpansion

echo ==========================================
echo   FinanceKit 3.0 快速啟動工具
echo ==========================================
echo.

:: 1. 啟動後端 API
echo [1/3] 正在啟動後端服務 (Port 8080)...
start "FK-Backend" cmd /k "cd /d %~dp0backend && venv\Scripts\activate && python -m uvicorn app.main:app --reload --port 8080"

:: 2. 啟動前台 UI
echo [2/3] 正在啟動前台開發環境 (Port 3001)...
start "FK-Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

:: 3. 等待服務就緒並開啟瀏覽器
echo [3/3] 正在準備開啟瀏覽器...
echo 稍候 5 秒鐘，確保伺服器已就緒...
timeout /t 5 /nobreak > nul

echo 正在開啟瀏覽器前往 http://localhost:3001 ...
start http://localhost:3001

echo.
echo ==========================================
echo   啟動完成！請保留啟動的視窗以維持運作。
echo ==========================================
pause
