@echo off
echo ========================================
echo   PREPARING FOR SCREEN RECORDING
echo ========================================
echo.
echo This script will help you prepare for recording.
echo.
echo CHECKLIST:
echo [ ] Close unnecessary applications
echo [ ] Turn off notifications (Win + A, then Focus Assist)
echo [ ] Set screen resolution to 1920x1080
echo [ ] Test your microphone
echo [ ] Have water ready
echo.
echo ========================================
echo   TERMINAL SETUP
echo ========================================
echo.
echo Increasing font size for better visibility...
echo Right-click this window's title bar
echo Go to: Properties ^> Font ^> Size 16 or 18
echo.
pause
echo.
echo ========================================
echo   READY TO START
echo ========================================
echo.
echo You will need TWO terminal windows:
echo.
echo TERMINAL 1 (Server):
echo   cd "c:\Users\mayan\OneDrive\Desktop\bharat climate testing\bharat-climate-main\bharat-climate-main"
echo   python -m uvicorn mcp_server.main:app --host 0.0.0.0 --port 8000
echo.
echo TERMINAL 2 (Demo):
echo   cd "c:\Users\mayan\OneDrive\Desktop\bharat climate testing\bharat-climate-main\bharat-climate-main"
echo   python demo_for_hr.py
echo.
echo BROWSER:
echo   http://localhost:8000/docs
echo.
echo ========================================
echo Press any key to open the recording guide...
pause > nul
start SCREEN_RECORDING_GUIDE.md
echo.
echo Good luck with your recording! 🎥
echo.
pause
