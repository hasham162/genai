# ReplyPilot Public Deployment Script
# This script deploys the backend publicly via ngrok for WhatsApp integration

Write-Host "===============================================" -ForegroundColor Green
Write-Host "ReplyPilot - Public Deployment via ngrok" -ForegroundColor Green
Write-Host "===============================================" -ForegroundColor Green
Write-Host ""

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendDir = Join-Path $projectRoot "backend"

# Step 1: Check if backend is running
Write-Host "[1/3] Checking backend status..." -ForegroundColor Yellow
$backendProcess = Get-Process -Name "python" -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -like "*uvicorn*app.main*8000*" }

if ($backendProcess) {
    Write-Host "✓ Backend is already running (PID: $($backendProcess.Id))" -ForegroundColor Green
} else {
    Write-Host "Starting backend on port 8000..." -ForegroundColor Yellow
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$backendDir'; python -m uvicorn app.main:app --reload --port 8000" -WindowStyle Normal
    Start-Sleep -Seconds 3
    Write-Host "✓ Backend started" -ForegroundColor Green
}

Write-Host ""

# Step 2: Start ngrok
Write-Host "[2/3] Starting ngrok tunnel..." -ForegroundColor Yellow
Write-Host "Public tunnel is starting on port 8000..." -ForegroundColor Cyan

# Start ngrok in background and capture output
$ngrokProcess = Start-Process ngrok -ArgumentList "http", "8000", "--log=stdout" -PassThru -NoNewWindow -RedirectStandardOutput "$env:TEMP\ngrok.log"
Start-Sleep -Seconds 3

# Read ngrok log to find the public URL
$ngrokLog = Get-Content "$env:TEMP\ngrok.log" -Tail 50
$publicUrl = $ngrokLog | Select-String "url=" | Select-Object -First 1 | ForEach-Object { $_.Line -replace ".*url=", "" -replace "\s.*", "" }

if (-not $publicUrl) {
    # Try alternative: query ngrok API
    try {
        $ngrokStatus = curl.exe "http://localhost:4040/api/tunnels" 2>$null | ConvertFrom-Json
        $publicUrl = $ngrokStatus.tunnels[0].public_url
    } catch {
        Write-Host "⚠ Could not auto-detect ngrok URL. Please check ngrok window." -ForegroundColor Yellow
        Write-Host "  Visit http://localhost:4040 to see tunnels" -ForegroundColor Cyan
    }
}

Write-Host ""

# Step 3: Display configuration
Write-Host "[3/3] Deployment Configuration" -ForegroundColor Yellow
Write-Host ""
Write-Host "✓ Backend URL (Local):  http://localhost:8000" -ForegroundColor Green
Write-Host "✓ Backend URL (Public): $publicUrl" -ForegroundColor Green
Write-Host "✓ ngrok Dashboard:      http://localhost:4040" -ForegroundColor Green
Write-Host ""

Write-Host "===============================================" -ForegroundColor Green
Write-Host "WHATSAPP WEBHOOK SETUP (IN META BUSINESS MANAGER)" -ForegroundColor Green
Write-Host "===============================================" -ForegroundColor Green
Write-Host ""
Write-Host "1. Open Meta Business Manager" -ForegroundColor Cyan
Write-Host "2. Go to: WhatsApp > Settings > Configuration" -ForegroundColor Cyan
Write-Host "3. Set Callback URL to:" -ForegroundColor Cyan
Write-Host "   $publicUrl/api/whatsapp/webhook" -ForegroundColor White
Write-Host ""
Write-Host "4. Set Verify Token to:" -ForegroundColor Cyan
Write-Host "   replypilot_webhook_token_2024" -ForegroundColor White
Write-Host ""
Write-Host "5. Click 'Verify and Save'" -ForegroundColor Cyan
Write-Host "6. Enable events:" -ForegroundColor Cyan
Write-Host "   ☑ messages" -ForegroundColor Cyan
Write-Host "   ☑ message_status" -ForegroundColor Cyan
Write-Host ""

Write-Host "===============================================" -ForegroundColor Green
Write-Host "TESTING" -ForegroundColor Green
Write-Host "===============================================" -ForegroundColor Green
Write-Host ""
Write-Host "1. Send a WhatsApp message to your bot number" -ForegroundColor Cyan
Write-Host "2. Watch backend logs (first PowerShell window)" -ForegroundColor Cyan
Write-Host "3. Check ngrok dashboard: http://localhost:4040" -ForegroundColor Cyan
Write-Host ""

Write-Host "===============================================" -ForegroundColor Green
Write-Host "⏱  Deployment complete! Public tunnel is live." -ForegroundColor Green
Write-Host "===============================================" -ForegroundColor Green
Write-Host ""
Write-Host "Press Ctrl+C to stop ngrok (backend continues running)" -ForegroundColor Yellow

# Keep script running
Wait-Process -Id $ngrokProcess.Id
