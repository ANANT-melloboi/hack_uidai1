@echo off
echo.
echo 🛡️  Aadhaar Integrity Shield - Proactive Anomaly Detection System
echo =================================================================
echo.
echo Select an option:
echo.
echo 1. Run Complete Analysis
echo 2. Launch Interactive Dashboard  
echo 3. Test Real Data Integration
echo 4. Verify Installation
echo 5. Exit
echo.
choice /C 12345 /M "Enter your choice"

if errorlevel 5 goto exit
if errorlevel 4 goto verify
if errorlevel 3 goto test
if errorlevel 2 goto dashboard
if errorlevel 1 goto analysis

:analysis
echo.
echo Running complete analysis...
python main.py
pause
goto end

:dashboard
echo.
echo Launching interactive dashboard...
streamlit run app.py
goto end

:test
echo.
echo Testing real data integration...
python test_real_data.py
pause
goto end

:verify
echo.
echo Verifying installation...
python test_installation.py
pause
goto end

:exit
echo.
echo Thank you for using Aadhaar Integrity Shield!
exit /b

:end
pause