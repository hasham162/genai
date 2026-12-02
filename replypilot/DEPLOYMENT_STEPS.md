# ReplyPilot Public Deployment Guide

## Overview
This guide walks you through deploying ReplyPilot backend publicly so it can receive WhatsApp messages via Meta's WhatsApp Business API.

**What you'll do:**
1. Run deployment script (ngrok + backend start automatically)
2. Copy the public URL from ngrok
3. Configure webhook in Meta Business Manager
4. Test with a real WhatsApp message

**Time required:** ~10 minutes (first time), 2 minutes (subsequent demos)

---

## Step 1: Verify Backend Credentials

Your `.env` file already has WhatsApp credentials:
- ✅ `WHATSAPP_API_KEY` — configured
- ✅ `WHATSAPP_PHONE_NUMBER_ID` — configured  
- ✅ `WHATSAPP_BUSINESS_ACCOUNT_ID` — configured
- ✅ `WHATSAPP_WEBHOOK_VERIFY_TOKEN` — `replypilot_webhook_token_2024`

No action needed here—ready to go!

---

## Step 2: Deploy Backend via ngrok

### Option A: Automated PowerShell Script (Recommended)

```powershell
# From project root directory:
cd d:\ai projects\genai\replypilot
.\DEPLOY_NGROK.ps1
```

This script will:
- ✓ Check if backend is running
- ✓ Start backend if needed
- ✓ Launch ngrok tunnel
- ✓ Display public URL
- ✓ Show webhook setup instructions

### Option B: Manual Batch File

```cmd
# From project root directory:
cd d:\ai projects\genai\replypilot
DEPLOY_NGROK.bat
```

### Option C: Manual Steps

If scripts don't work, do this manually:

**Terminal 1 - Backend:**
```powershell
cd d:\ai projects\genai\replypilot\backend
python -m uvicorn app.main:app --reload --port 8000
```

**Terminal 2 - ngrok:**
```powershell
ngrok http 8000
```

You should see:
```
ngrok by @inconshrevable                           (Ctrl+C to quit)

Session Status    online
Account          your-account
Version           3.39.13
Region            us-cal (United States, California)
Web Interface     http://127.0.0.1:4040
Forwarding        https://abc123def456.ngrok.io -> http://localhost:8000

Connections       ttl opn rt1 rt5 p95
                   0   0   0.00 0.00 0.00
```

**Copy this URL:** `https://abc123def456.ngrok.io`

---

## Step 3: Configure WhatsApp Webhook in Meta

### Where to Find Settings

1. Open **Meta Business Manager**: https://business.facebook.com
2. Navigate to **Apps & Assets > Apps**
3. Select **WhatsApp Business**
4. Go to **Settings > Configuration**

### Webhook Configuration

Look for the **"Webhooks"** section and fill in:

| Field | Value |
|-------|-------|
| **Callback URL** | `https://[YOUR-NGROK-URL]/api/whatsapp/webhook` |
| **Verify Token** | `replypilot_webhook_token_2024` |

**Example:**
```
Callback URL: https://abc123def456.ngrok.io/api/whatsapp/webhook
Verify Token: replypilot_webhook_token_2024
```

### Subscribe to Events

After entering the callback URL and token, click **"Verify and Save"**.

Then enable these **Webhook Events**:
- ☑ **messages** (to receive incoming messages)
- ☑ **message_status** (to track delivery status)

---

## Step 4: Test the Deployment

### Method 1: Real WhatsApp Message

1. Send a WhatsApp message to your bot number from your phone
2. Watch the **backend terminal** for logs showing the message received
3. You should see a response from ReplyPilot within 2-3 seconds

**Example backend output:**
```
INFO:     127.0.0.1:34567 - "POST /api/whatsapp/webhook HTTP/1.1" 200 OK
Received WhatsApp message: "Tell me about your shirts"
Processing intent classification...
Retrieving product data...
Generating response...
Response sent: "We have several shirt options available..."
```

### Method 2: Test via Chat Simulator

While ngrok is running, the Chat Simulator also works:

1. Open **http://localhost:5173** in browser
2. Send test messages
3. Verify responses appear

---

## Step 5: Monitor the Deployment

### ngrok Dashboard

View all requests in real-time:
- **URL:** http://localhost:4040
- Shows all HTTP requests/responses
- Useful for debugging webhook calls

### Backend Logs

Check the backend terminal window for:
- Message received logs
- Intent classification results
- Product retrieval logs
- Response generation
- Any errors

---

## Important Notes

### URL Changes for Each Demo

⚠️ **Important:** Each time you restart ngrok, you get a **new URL**.

**For each new demo, you must:**
1. Start ngrok (get new URL)
2. Update the **Callback URL** in Meta (keep verify token the same)
3. Click **"Verify and Save"** again
4. Test with a message

**You do NOT need to:**
- Reconfigure the verify token
- Re-enable webhook events
- Create a new webhook

This takes ~2 minutes per demo.

### Webhook Reuse

The webhook configuration in Meta persists. You only change the **URL** when ngrok restarts.

---

## Keeping the Deployment Running

### For 10-Minute Demo

Just keep both windows open (backend + ngrok). Once configured, you can:
1. Send multiple WhatsApp messages
2. Show responses working in real-time
3. Demo continues as long as windows are open

### Stopping Deployment

- **To stop ngrok:** Press `Ctrl+C` in ngrok window (backend keeps running)
- **To stop backend:** Press `Ctrl+C` in backend window
- **To restart:** Just run the script again

---

## Troubleshooting

### "Webhook verification failed"

**Causes:**
- Wrong callback URL in Meta (typo or missing `/api/whatsapp/webhook`)
- Wrong verify token
- Backend not running

**Fix:**
1. Verify backend is running: `http://localhost:8000` should respond
2. Check callback URL matches exactly: `https://[ngrok-url]/api/whatsapp/webhook`
3. Check verify token: `replypilot_webhook_token_2024`
4. Try again in Meta

### "ngrok connection refused"

**Cause:** Backend not running

**Fix:**
```powershell
cd d:\ai projects\genai\replypilot\backend
python -m uvicorn app.main:app --reload --port 8000
```

### "No response from chatbot"

**Causes:**
- Webhook not verified in Meta
- Events not enabled
- Wrong phone number ID

**Fix:**
1. Check ngrok dashboard: http://localhost:4040
2. Send a test message
3. Look for POST request to `/api/whatsapp/webhook`
4. If no request appears, webhook isn't configured correctly

### "Long response times"

**Normal:** First response takes 3-5 seconds (LLM processing)
**Subsequent:** 1-2 seconds

---

## Next Steps

After deployment works:

1. **Practice dual demo:**
   - Chat Simulator (4 min)
   - Real WhatsApp (3 min)
   - Total: 10 min + Q&A

2. **Prepare presentation:**
   - Review `PRESENTATION_OUTLINE.md`
   - Export to PDF
   - Practice 5-minute pitch

3. **Submit materials:**
   - Presentation PDF
   - Architecture document
   - Working backend (this deployment)
   - Demo video or live demo

---

## Support

If you get stuck:
1. Check the backend logs (first PowerShell window)
2. Check ngrok dashboard: http://localhost:4040
3. Verify callback URL in Meta is exactly right
4. Make sure backend is accessible: `http://localhost:8000`

You're ready to go! Run the deployment script and follow the on-screen instructions.
