@echo off
echo ===================================================
echo             Starting MaraRAG Streamlit App
echo ===================================================
echo.
echo Please wait while the AI research dashboard boots up...
echo.
cd backend
call venv\Scripts\activate.bat
streamlit run streamlit_app.py
pause
