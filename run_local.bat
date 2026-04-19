@echo off
echo ================================================
echo   WanderWise - AI Budget Travel Planner
echo ================================================
echo.
echo Installing dependencies...
pip install -r requirements.txt
echo.
echo Starting server...
echo   App:  http://localhost:5000
echo   Tip:  Add your GROQ_API_KEY in config.py or .env
echo.
python app.py
