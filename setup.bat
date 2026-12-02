@echo off
REM Windows ke liye one-click setup
echo Packages install ho rahe hain...
python -m pip install -r requirements.txt
if not exist .env (
  copy .env.example .env
  echo.
  echo .env bana di gayi hai. Usay Notepad mein kholo aur PEXELS_API_KEY / ANTHROPIC_API_KEY bharo.
)
echo.
python doctor.py
pause
