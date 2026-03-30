@echo off
REM SmartCampus+ Quick Start - Windows
echo.
echo  SmartCampus+ - Starting Backend Server
echo  =========================================
echo.
echo  Installing dependencies...
pip install flask flask-cors opencv-python numpy Pillow -q
echo.
echo  Dependencies installed!
echo.
echo  Starting Flask server...
echo  Web Interface: Open index.html in your browser
echo  API Server: http://localhost:5000
echo.
echo  Login Credentials:
echo  - Student: student@campus.edu / student123
echo  - Admin: admin@campus.edu / admin123
echo.
echo  Press Ctrl+C to stop the server
echo.
python app.py
pause
