@echo off
echo =======================================================
echo Starting MaraRAG Backend and Frontend...
echo =======================================================

:: Start FastAPI Backend in a new window
start cmd /k "cd backend && call venv\Scripts\activate && uvicorn app.main:app --reload --port 8000"

:: Start Vite Frontend in a new window
start cmd /k "cd frontend && npm run dev"

echo.
echo Application is booting...
echo - Backend API will be at http://127.0.0.1:8000
echo - Frontend UI will be at http://localhost:5173 (browser will open automatically if configured)
echo.
echo Keep both command prompt windows open while using the application!
pause
