@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  py -m venv .venv
)
call .venv\Scripts\activate.bat
python -m pip install -r requirements.txt
if not exist .env (
  copy .env.example .env
  echo.
  echo Created .env. Edit it and enter your MySQL password, then run this file again.
  pause
  exit /b 1
)
cd frontend
call npm install
if errorlevel 1 goto failed
call npm run build
if errorlevel 1 goto failed
cd ..
python app.py
goto end
:failed
echo Build failed. Check the error above.
pause
:end
