@echo off
REM ReplyPilot Public Deployment Script
REM This script deploys the backend publicly via ngrok for WhatsApp integration

setlocal enabledelayedexpansion

echo.
echo ===============================================
echo ReplyPilot - Public Deployment via ngrok
echo ===============================================
echo.

set "projectRoot=%~dp0"
set "backendDir=%projectRoot%backend"

REM Step 1: Start backend
echo [1/2] Starting backend on port 8000...
cd /d "%backendDir%"
start "ReplyPilot Backend" cmd /k "python -m uvicorn app.main:app --reload --port 8000"
timeout /t 3 /nobreak

echo.
echo [2/2] Starting ngrok tunnel...
echo.

REM Step 2: Start ngrok (shows public URL in its own window)
ngrok http 8000

echo.
echo ===============================================
echo WHATSAPP WEBHOOK SETUP (IN META BUSINESS MANAGER)
echo ===============================================
echo.
echo 1. Open Meta Business Manager
echo 2. Go to: WhatsApp ^> Settings ^> Configuration
echo 3. Set Callback URL to: https://[YOUR-NGROK-URL]/api/whatsapp/webhook
echo 4. Set Verify Token to: replypilot_webhook_token_2024
echo 5. Click 'Verify and Save'
echo 6. Enable events: messages, message_status
echo.
echo Note: Copy the HTTPS URL from the ngrok window above
echo.
echo ===============================================

pause
