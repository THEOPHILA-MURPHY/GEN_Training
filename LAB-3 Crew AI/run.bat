@echo off
echo Installing dependencies...
pip install -r requirements.txt

echo.
echo Starting FastAPI Server...
echo The UI will be available at http://localhost:8000
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
pause
