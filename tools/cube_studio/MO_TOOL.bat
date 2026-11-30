@echo off
chcp 65001 >nul
cd /d "%~dp0"
title cube_studio launcher
:menu
cls
echo.
echo  cube_studio - tao cube fpSup (offline, KHONG ghi the)
echo -------------------------------------------------------
echo   [1] Chay preset 01_vivid_standard -^> out\my_look.cube
echo   [2] Mo README.md bang Notepad
echo   [3] Mo PowerShell tai thu muc nay
echo   [0] Thoat
echo.
set /p c=Chon: 
if "%c%"=="1" goto run
if "%c%"=="2" goto readme
if "%c%"=="3" goto ps
if "%c%"=="0" exit /b
goto menu

:run
cls
python cube_studio.py --config presets\01_vivid_standard.json --out out\my_look.cube --preview "E:\DCIM\965SIGMA\SDIM1620.JPG" --compare "E:\DCIM\965SIGMA\SDIM1621.JPG"
echo.
pause
goto menu

:readme
start notepad README.md
goto menu

:ps
start powershell -NoExit -Command "Set-Location -LiteralPath '%~dp0'"
goto menu
