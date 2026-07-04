@echo off
chcp 65001 >nul
echo ==============================================
echo   Claude Code Traffic Light - Installer
echo ==============================================
echo.

:: Find Python
set PYTHON=
for %%p in (python.exe python3.exe) do (
    where %%p >nul 2>&1
    if !errorlevel!==0 (
        for /f "delims=" %%i in ('where %%p') do set PYTHON=%%i
        goto :found
    )
)
echo [ERROR] Python not found. Install Python 3.8+ with tkinter support.
pause & exit /b 1

:found
echo [OK] Python: %PYTHON%

:: Verify tkinter
%PYTHON% -c "import tkinter" >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] tkinter not available.
    pause & exit /b 1
)
echo [OK] tkinter available

:: Configure hooks
set "DIR=%~dp0"
set "DIR=%DIR:~0,-1%"
set "SU=%DIR:\=/%/status_updater.py"
set "PY=%PYTHON:\=/%"

echo [INFO] Configuring Claude Code hooks...
%PYTHON% -c "
import json
from pathlib import Path
cfg = Path.home() / '.claude' / 'settings.json'
su = '%SU%'
py = '%PY%'
with open(cfg, 'r', encoding='utf-8') as f:
    c = json.load(f)
c['hooks'] = {
    'SessionStart':      [{'matcher':'','hooks':[{'type':'command','command':f'{py} {su} start'}]}],
    'PermissionRequest': [{'matcher':'','hooks':[{'type':'command','command':f'{py} {su} yellow \"needs auth\"'}]}],
    'PermissionDenied':  [{'matcher':'','hooks':[{'type':'command','command':f'{py} {su} green \"running\"'}]}],
    'PostToolUse':       [{'matcher':'','hooks':[{'type':'command','command':f'{py} {su} green \"running\"'}]}],
    'SessionEnd':        [{'matcher':'','hooks':[{'type':'command','command':f'{py} {su} stop'}]}],
    'StopFailure':       [{'matcher':'','hooks':[{'type':'command','command':f'{py} {su} stop'}]}],
}
allow = c.get('permissions',{}).get('allow',[])
rule = f'Bash({py} {su} *)'
if rule not in allow:
    allow.append(rule)
    c.setdefault('permissions',{})['allow'] = allow
with open(cfg, 'w', encoding='utf-8') as f:
    json.dump(c, f, ensure_ascii=False, indent=2)
print('[OK] Hooks configured')
"

echo.
echo ==============================================
echo   Done! Restart Claude Code to see the widget.
echo ==============================================
pause