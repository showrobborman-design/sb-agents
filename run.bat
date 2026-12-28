@echo off
REM JARVIS launcher (Windows)
cd /d "%~dp0"
if not exist .env (
    echo [ERROR] .env file not found!
    echo.
    echo Please do this first:
    echo 1. Copy .env.example and rename the copy to .env
    echo 2. Open .env in Notepad
    echo 3. Put your Groq API key after GROQ_API_KEY=
    echo 4. Save, then double-click run.bat again
    echo.
    echo Full Bengali guide: WINDOWS_SETUP_BN.md
    pause
    exit /b 1
)
echo Starting JARVIS...
python -m pip install -q -r requirements.txt
python main.py
pause
