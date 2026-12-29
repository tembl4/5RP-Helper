@echo off
chcp 65001 >nul
taskkill /F /IM GTA5_RP_Helper.exe >nul 2>&1
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist GTA5_RP_Helper.spec del /q GTA5_RP_Helper.spec
pyinstaller --clean --onefile --windowed --uac-admin --icon=icon.ico --add-data "icon.ico;." --name "GTA5_RP_Helper" app.py
pause