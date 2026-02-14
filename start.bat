@echo off
chcp 65001 >nul
echo [启动] 便便小助手噗噗...
echo.
cd /d "%~dp0"
python pypu_desktop.py
if errorlevel 1 (
    echo.
    echo [错误] 无法运行程序
    echo 请确保已安装 Python 3
    pause
)
