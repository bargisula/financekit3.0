@echo off
chcp 65001 >nul
echo ========================================
echo    FinanceKit 一鍵啟動
echo ========================================
echo.

REM 檢查虛擬環境是否存在
if not exist "venv" (
    echo 虛擬環境不存在，請先執行 start_env.bat
    pause
    exit /b 1
)

REM 啟動虛擬環境
call venv\Scripts\activate.bat

REM 檢查主程式是否存在
if not exist "main_V2.py" (
    echo 錯誤: 未找到 main_V2.py 文件
    echo 請確保在正確的專案目錄下執行
    pause
    exit /b 1
)

REM 檢查環境變數文件
if exist ".env" (
    echo 找到 .env 配置文件
) else (
    echo 警告: 未找到 .env 文件，AI 功能可能無法使用
    echo 請在專案根目錄創建 .env 文件並添加您的 API 金鑰
)

echo.
echo 正在啟動 FinanceKit...
echo 瀏覽器將自動開啟 http://localhost:8501
echo.
echo 按 Ctrl+C 可停止應用程式
echo ========================================

REM 啟動 Streamlit 應用
streamlit run main_V2.py

REM 如果應用程式結束，顯示訊息
echo.
echo FinanceKit 已停止運行
pause