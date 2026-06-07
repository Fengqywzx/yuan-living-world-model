@echo off
chcp 65001 >nul
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
set LANG=zh_CN.UTF-8

echo ╔══════════════════════════════════════════════════╗
echo ║  渊 · 活体世界模型 · 启动器                       ║
echo ║  编码: UTF-8 | 中文输入: 已优化                   ║
echo ╚══════════════════════════════════════════════════╝
echo.
echo 选择界面:
echo   1) 统一界面 (对话+监控+投喂+测试) [推荐]
echo   2) 直接对话 (对话+状态+思维流)
echo   3) 生命监视器 (全屏监控面板)
echo.
set /p choice="输入数字 (1-3): "

if "%choice%"=="1" (
    python "%~dp0interface\unified.py"
) else if "%choice%"=="2" (
    python "%~dp0interface\console.py"
) else if "%choice%"=="3" (
    python "%~dp0interface\monitor.py"
) else (
    echo 无效选择，启动统一界面...
    python "%~dp0interface\unified.py"
)

pause
