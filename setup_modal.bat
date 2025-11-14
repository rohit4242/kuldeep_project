@echo off
REM Setup script for Modal.com configuration (Windows)

echo ==========================================
echo Modal.com Setup for Indian Recipe LLM
echo ==========================================
echo.

REM Check if modal is installed
modal --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Modal CLI not found. Installing...
    pip install modal
) else (
    echo [OK] Modal CLI is already installed
)

echo.
echo Step 1: Authenticate with Modal
echo ---------------------------------------
echo This will open a browser window to authenticate.
pause
modal token new

echo.
echo [OK] Setup complete!
echo.
echo Note: Using NousResearch/Llama-3.2-1B (no token required)
echo.
echo Next steps:
echo 1. Run: python prepare_data.py
echo 2. Run: modal run train_modal.py
echo 3. Run: modal deploy deploy_modal.py
echo.
echo ==========================================
pause

