@echo off
setlocal EnableExtensions EnableDelayedExpansion
title Dhan Risk-Based Auto-Quantity Setup

REM Change to the folder where this .bat is located
cd /d "%~dp0"

echo.
echo === Checking Python ===
python --version >nul 2>&1
if errorlevel 1 (
  echo [!] Python not found in PATH. Please install Python 3.10+ and rerun.
  pause
  exit /b 1
)

echo.
echo === Creating virtual environment (.venv) ===
python -m venv .venv
if errorlevel 1 (
  echo [!] Failed to create venv. Check your Python installation.
  pause
  exit /b 1
)

echo.
echo === Activating virtual environment ===
call ".venv\Scripts\activate.bat"
if errorlevel 1 (
  echo [!] Failed to activate venv.
  pause
  exit /b 1
)

echo.
echo === Upgrading pip ===
python -m pip install --upgrade pip
if errorlevel 1 (
  echo [!] Failed to upgrade pip.
  pause
  exit /b 1
)

echo.
echo === Installing requirements ===
if not exist "requirements.txt" (
  echo [!] requirements.txt not found in this folder. Make sure you placed this .bat inside the project.
  pause
  exit /b 1
)
pip install -r requirements.txt
if errorlevel 1 (
  echo [!] pip install failed.
  pause
  exit /b 1
)

echo.
echo === Environment (.env) ===
if not exist ".env" (
  echo .env not found. Let's create one.
  set /p DHAN_CLIENT_ID=Enter DHAN_CLIENT_ID: 
  set /p DHAN_ACCESS_TOKEN=Enter DHAN_ACCESS_TOKEN: 
  > ".env" echo DHAN_CLIENT_ID=!DHAN_CLIENT_ID!
  >> ".env" echo DHAN_ACCESS_TOKEN=!DHAN_ACCESS_TOKEN!
  echo Created .env
) else (
  echo .env already exists. Skipping.
)

echo.
echo === Choose what to run ===
echo   [1] Streamlit UI  (risk-based auto quantity tool)
echo   [2] Webhook server (for TradingView alerts)
choice /c 12 /n /m "Select option (1/2): "
if errorlevel 2 goto run_webhook
if errorlevel 1 goto run_streamlit

:run_streamlit
echo.
echo Launching Streamlit UI...
streamlit run streamlit_app.py
goto end

:run_webhook
echo.
echo Launching FastAPI webhook server on port 7860...
uvicorn webhook:app --host 0.0.0.0 --port 7860 --reload
goto end

:end
echo.
echo Done.
pause
