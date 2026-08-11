@echo off
cd /d %~dp0
echo Installing Python dependencies...
pip install -r requirements.txt -q
echo Ensuring Playwright Chromium is installed...
playwright install chromium
echo Opening dashboard...
start http://127.0.0.1:8000
echo Starting Kick Stream Monitor on http://127.0.0.1:8000
python app.py
pause
