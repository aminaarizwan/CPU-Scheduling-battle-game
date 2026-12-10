@echo off
cd /d "%~dp0"
echo Installing requirements (first time only)...
python -m pip install -r requirements.txt
echo.
echo Starting CPU Scheduling Battle Arena...
echo (The first start can take 10-20 seconds. Keep this window open.)
python -m streamlit run app.py
pause
