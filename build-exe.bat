@echo off
REM SB Agents v7.3 - 1-click EXE builder (Windows)
REM Builds dist\SB.exe with the SB icon, then creates Desktop + Start Menu shortcuts
REM so SB is found in Windows Search / app list. Python is needed only for this build.
cd /d "%~dp0"
echo [1/5] Installing packages...
python -m pip install -q -r requirements.txt pyinstaller
if errorlevel 1 goto :fail
echo [2/5] Code obfuscation (if PyArmor is available)...
python -m pip install -q pyarmor 2>nul
pyarmor gen -O obf web.py api_settings.py auth.py updater.py trainer.py brain.py skills.py memory.py agents.py guardrail.py video_pipeline.py 2>nul
if exist obf\web.py (set SRC=obf) else (set SRC=.)
echo [3/5] Building SB.exe (2-5 minutes)...
python -m PyInstaller --onefile --windowed --noconfirm --name SB --icon sb.ico --version-file version_info.txt --add-data "soul.yaml;." --add-data "sb.ico;." --add-data "sb.png;." --add-data "agents_pkg;agents_pkg" --hidden-import api_settings --hidden-import trainer --hidden-import auth --hidden-import updater --hidden-import agents --hidden-import guardrail --hidden-import webview %SRC%\web.py
if errorlevel 1 goto :fail
echo [4/5] Creating Desktop and Start Menu shortcuts (SB)...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$exe=(Resolve-Path 'dist\SB.exe').Path; $icon=(Resolve-Path 'sb.ico').Path; $ws=New-Object -ComObject WScript.Shell; foreach($dir in @([Environment]::GetFolderPath('Desktop'), (Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu\Programs'))){ $lnk=$ws.CreateShortcut((Join-Path $dir 'SB.lnk')); $lnk.TargetPath=$exe; $lnk.WorkingDirectory=(Split-Path $exe); $lnk.IconLocation=$icon; $lnk.Description='SB Agents - AI assistant'; $lnk.Save() }"
echo [5/5] Done!
echo.
echo SB is ready. You will find it here:
echo   - Desktop: SB shortcut (double-click)
echo   - Windows Search / Start Menu: type SB
echo   - File: dist\SB.exe
echo Note: an EXE can never be made fully unbreakable; obfuscation + packaging makes it much harder.
pause
exit /b 0
:fail
echo.
echo Build failed. Check that Python is installed with "Add python.exe to PATH" ticked, then run again.
pause
exit /b 1
