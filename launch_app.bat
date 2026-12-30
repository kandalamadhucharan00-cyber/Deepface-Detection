@echo off
REM Launch DeepFake Detection System
REM This script starts the Streamlit web application

echo ====================================
echo DeepFake Detection System
echo ====================================
echo.
echo Starting Streamlit application...
echo.
echo The app will open in your default browser at:
echo http://localhost:8501
echo.
echo Press Ctrl+C to stop the application
echo.

cd /d "%~dp0"
streamlit run app.py

pause
