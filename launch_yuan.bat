@echo off
chcp 65001 >/dev/null
title 渊 · 活体世界模型
echo.
echo ╔══════════════════════════════════════╗
echo ║  渊 · 活体世界模型                   ║
echo ║  Living World Model                  ║
echo ╚══════════════════════════════════════╝
echo.
echo  [1] 统一对话界面 (对话+监控+投喂)
echo  [2] 全屏对话界面
echo  [3] 生命体征监视器
echo  [4] 24/7 Daemon 自主运行
echo  [5] 发布管道
echo  [6] 退出
echo.
set /p choice="选择 (1-6): "
if "%choice%"=="1" python interface/unified.py
if "%choice%"=="2" python interface/console.py
if "%choice%"=="3" python interface/monitor.py
if "%choice%"=="4" python core/orchestrator.py daemon --interval 300
if "%choice%"=="5" python interface/publish_bridge.py
if "%choice%"=="6" exit
pause
