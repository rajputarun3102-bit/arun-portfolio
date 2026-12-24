@echo off
cd /d "%~dp0"
echo ========================================
echo        SKILLVERSE - 3D LEARNING RPG
echo ========================================
where python >nul 2>nul
if errorlevel 1 (
  echo Python was not found. Install Python 3.10+ and try again.
  pause
  exit /b 1
)
python -m pip install -r requirements.txt
if errorlevel 1 (
  echo Dependency installation failed.
  pause
  exit /b 1
)
echo.
echo Starting SkillVerse...
echo The mentor demo will open automatically in a moment.
start "SkillVerse Server" cmd /c "timeout /t 2 >nul & start http://127.0.0.1:5000/mentor-demo"
python app.py
pause
