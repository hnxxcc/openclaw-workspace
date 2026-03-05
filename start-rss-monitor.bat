@echo off
REM 财经 RSS 监控启动脚本
REM 可以添加到 Windows 任务计划程序实现定时执行

echo ======================================
echo   财经 RSS 监控器
echo   %date% %time%
echo ======================================
echo.

REM 设置 PowerShell 执行策略
powershell -ExecutionPolicy Bypass -File "%~dp0finance-rss-monitor.ps1"

echo.
echo 按任意键退出...
pause >nul
