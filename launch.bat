@echo off
chcp 65001 >/dev/null
cd /d "C:\Users\18612\Desktop\万子轩的项目2\渊"
echo.
echo ╔══════════════════════════════════════╗
echo ║  渊 · 活体世界模型                   ║
echo ╚══════════════════════════════════════╝
echo  [0] 一键全启动(后台+界面)
echo  [1] 统一对话界面
echo  [2] 全屏对话
echo  [3] 监视器
echo  [4] 后台Daemon(无窗口)
echo  [5] 持续投喂器(无窗口)
echo  [6] 全停
echo.
set /p c="> "
if "%c%"=="0" goto all
if "%c%"=="1" python interface/unified.py
if "%c%"=="2" python interface/console.py
if "%c%"=="3" python interface/monitor.py
if "%c%"=="4" start "" launch_daemon.vbs
if "%c%"=="5" start "" pythonw core/auto_feeder.py
if "%c%"=="6" goto stop
goto end

:all
start "" launch_daemon.vbs
timeout /t 3 /nobreak >/dev/null
python interface/unified.py
goto end

:stop
taskkill /f /im pythonw.exe /t 2>/dev/null
taskkill /f /im python.exe /t 2>/dev/null
echo 已停止所有进程
goto end

:end
