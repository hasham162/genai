# WhatsApp Integration Guide for ReplyPilot

This guide explains how to set up WhatsApp Business API integration with ReplyPilot so customers can reach your seller through WhatsApp.

## Table of Contents

1. [Quick Overview](#quick-overview)
2. [Prerequisites](#prerequisites)
3. [Step 1: Set Up Meta Business Manager](#step-1-set-up-meta-business-manager)
4. [Step 2: Create WhatsApp Business Account](#step-2-create-whatsapp-business-account)
5. [Step 3: Generate API Access Token](#step-3-generate-api-access-token)
6. [Step 4: Configure ReplyPilot](#step-4-configure-replypilot)
7. [Step 5: Set Up Webhook](#step-5-set-up-webhook)
8. [Step 6: Test the Integration](#step-6-test-the-integration)
9. [Troubleshooting](#troubleshooting)

## Quick Overview

ReplyPilot integrates with WhatsApp Business API to:
- **Receive** customer messages from WhatsApp
- **Process** them through the AI pipeline
- **Send** auto-responses or seller-approved replies back to customers
- **Track** message status (sent, delivered, read)

The flow:
```
Customer WhatsApp Message
         ↓
Webhook receives message → ReplyPilot pipeline processes it
         ↓
AI generates response (auto-send or approval needed)
         ↓
WhatsApp API sends reply back to customer
```

## Prerequisites

Before setting up WhatsApp integration, you need:

- ✅ **Meta Business Account** (free, sign up at business.facebook.com)
- ✅ **WhatsApp Business Account** (linked to your Meta Business Account)
- ✅ **A verified business phone number** (for WhatsApp)
- ✅ **ReplyPilot backend running** on a public URL (not localhost)
- ✅ **HTTPS enabled** on your server (WhatsApp requires HTTPS for webhooks)

## Step 1: Set Up Meta Business Manager

1. Go to [business.facebook.com](https://business.facebook.com)
2. Click "Create Account"
3. Fill in your business details
4. Verify your business (this may take 24-48 hours)

## Step 2: Create WhatsApp Business Account

1. In Meta Business Manager, go to **Apps & Assets → Apps**
2. Click **+ Add App**
3. Choose **Business** as the app type
4. Name your app: `ReplyPilot` (or your preferred name)
5. Go to your app dashboard
6. Click **+ Add Product**
7. Select **WhatsApp** and click **Set Up**
8. Choose **WhatsApp Business Account**
9. Create or select your business account
10. Add your business phone number (this is what customers will text)

## Step 3: Generate API Access Token

1. In your WhatsApp app settings, go to **Settings → API Setup**
2. Under "Access Tokens", click **Generate Token**
3. Select your WhatsApp Business Account
4. Choose **Manage apps** permission at minimum
5. The token will be displayed (save it securely - you'll need this!)

**Important:** This token has 24-hour expiration by default. For production:
- Use a system access token instead (longer validity)
- Store it securely in your .env file (never hardcode it)
- Rotate it regularly

## Step 4: Configure ReplyPilot

Update your `.env` file with WhatsApp credentials:

```env
# WhatsApp Configuration
WHATSAPP_API_KEY=your-generated-api-token-here
WHATSAPP_PHONE_NUMBER_ID=your-phone-number-id-here
WHATSAPP_BUSINESS_ACCOUNT_ID=your-business-account-id-here
WHATSAPP_WEBHOOK_VERIFY_TOKEN=replypilot_webhook_token_2024
FRONTEND_URL=http://localhost:5173
```

### Where to find these values:

**WHATSAPP_API_KEY**: The token you just generated

**WHATSAPP_PHONE_NUMBER_ID**: 
- Go to WhatsApp app settings → Accounts → Phone numbers
- Click your phone number
- Copy the "Phone number ID"

**WHATSAPP_BUSINESS_ACCOUNT_ID**:
- Go to WhatsApp app settings → Accounts
- Copy the "Business Account ID"

**WHATSAPP_WEBHOOK_VERIFY_TOKEN**:
- Create a secure token (any string you want)
- Same value should be used in Meta Business Manager webhook setup
- Example: `replypilot_webhook_token_2024`

## Step 5: Set Up Webhook

WhatsApp needs to send messages to your ReplyPilot backend via webhook.

### 5a. Make Your Backend Publicly Accessible

Your backend needs to be reachable from the internet with HTTPS.

**Options:**
1. **ngrok** (free, for testing):
   ```bash
   ngrok http 8000
   # This gives you a public URL like: https://abc123.ngrok.io
   ```

2. **Deploy to cloud** (production):
   - Heroku, AWS, GCP, DigitalOcean, etc.
   - Set up HTTPS/SSL certificate (most provide free SSL)

3. **Tunnel service**:
   - Cloudflare Tunnel
   - Tailscale
   - Other reverse proxy services

### 5b. Configure Webhook in Meta Business Manager

1. In your WhatsApp app, go to **Configuration → Webhooks**
2. Click **Configure** next to "Webhooks"
3. Fill in these fields:

   **Callback URL**:
   ```
   https://your-public-url.com/api/whatsapp/webhook
   ```
   Replace `your-public-url.com` with your actual domain/ngrok URL

   **Verify Token**:
   ```
   replypilot_webhook_token_2024
   ```
   (Same value as `WHATSAPP_WEBHOOK_VERIFY_TOKEN` in .env)

4. Click **Verify and Save**
   - Meta will send a GET request to verify
   - Your backend will respond with the token
   - If verification succeeds, you're done!

### 5c. Subscribe to Events

You need to tell Meta which events you want to receive:

1. In Webhooks configuration, go to **Manage webhook fields**
2. Enable these checkboxes:
   - ✅ `messages` (incoming customer messages)
   - ✅ `message_status` (delivery/read receipts)
   - ✅ `message_template_status_update` (template status)

3. Click **Done**

## Step 6: Test the Integration

### Test 1: Health Check

Check if WhatsApp integration is properly configured:

```bash
curl http://localhost:8000/api/whatsapp/health
```

Expected response:
```json
{
  "status": "healthy",
  "api_key_configured": true,
  "phone_number_id_configured": true,
  "message": "WhatsApp integration ready"
}
```

### Test 2: Send a Test Message

Using ReplyPilot API:

```bash
curl -X POST http://localhost:8000/api/whatsapp/send \
  -H "Content-Type: application/json" \
  -d '{
    "recipient_phone": "+923001234567",
    "message_text": "Test message from ReplyPilot"
  }'
```

Expected response:
```json
{
  "success": true,
  "message_id": "wamid.xxx",
  "status": "sent"
}
```

### Test 3: Receive a Message

Send a WhatsApp message to your business phone number. The flow:
1. Your customer texts your WhatsApp number
2. Meta sends webhook to ReplyPilot backend
3. Backend processes through AI pipeline
4. AI-generated response is sent back (or queued for approval)
5. Customer receives the reply

Check backend logs:
```bash
# If running with --reload
# You should see:
# INFO:app.api.whatsapp:Processing WhatsApp message from +923001234567
# INFO:app.services.pipeline:Processing message: "bhai shirt available hai?"
```

## Understanding Webhook Events

ReplyPilot's webhook handles three types of events:

### 1. Incoming Messages (`event_type: "message"`)
```json
{
  "object": "whatsapp_business_account",
  "entry": [{
    "changes": [{
      "value": {
        "messages": [{
          "from": "923001234567",
          "id": "wamid.xxx",
          "timestamp": "1234567890",
          "type": "text",
          "text": {"body": "bhai shirt M available hai?"}
        }],
        "contacts": [{
          "profile": {"name": "Ahmed"},
          "wa_id": "923001234567"
        }]
      }
    }]
  }]
}
```

**What happens:**
- Webhook parses the message
- Runs through ReplyPilot pipeline
- Sends AI response back via `whatsapp_client.send_message()`

### 2. Message Status Updates (`event_type: "status"`)
```json
{
  "value": {
    "statuses": [{
      "id": "wamid.xxx",
      "status": "delivered",
      "timestamp": "1234567890",
      "recipient_id": "923001234567"
    }]
  }
}
```

**Statuses received:**
- `sent` - Message sent to WhatsApp
- `delivered` - Delivered to customer's phone
- `read` - Customer read the message
- `failed` - Failed to deliver

### 3. Errors (`event_type: "error"`)
If something goes wrong, Meta sends error details:
```json
{
  "value": {
    "errors": [{
      "message": "Invalid request",
      "code": 1234
    }]
  }
}
```

## API Endpoints Reference

### GET /api/whatsapp/webhook
Webhook verification (called by Meta once during setup)

### POST /api/whatsapp/webhook
Receive incoming messages and events from WhatsApp

### POST /api/whatsapp/send
Send a message to a customer (testing)
```json
{
  "recipient_phone": "+923001234567",
  "message_text": "Your message here"
}
```

### GET /api/whatsapp/health
Check integration health status

### GET /api/whatsapp/status/{message_id}
Get delivery status of a sent message

## Troubleshooting

### "Webhook verification failed"

**Problem:** Meta sends GET request but webhook validation fails

**Solutions:**
1. Check `WHATSAPP_WEBHOOK_VERIFY_TOKEN` matches in both .env and Meta Business Manager
2. Ensure your callback URL is correct (must start with `https://`)
3. Backend must be publicly accessible (test with curl from another computer)

### "Messages not being received"

**Problem:** Customer sends message but nothing happens in ReplyPilot

**Solutions:**
1. Verify webhook is registered: check Meta Business Manager webhooks section
2. Verify webhook fields are subscribed (`messages` checkbox enabled)
3. Check ReplyPilot logs for errors
4. Test that your backend is reachable: `curl https://your-url.com/api/whatsapp/health`
5. Check firewall/routing (is port 443 open?)

### "Messages sent but not delivered"

**Problem:** `success: true` in response but customer doesn't receive message

**Solutions:**
1. Check message status: use `/api/whatsapp/status/{message_id}`
2. Verify phone number format (must include country code: +92 for Pakistan)
3. Check API quota (WhatsApp has rate limits)
4. Check business account verification status

### "Invalid API key"

**Problem:** 401 Unauthorized errors

**Solutions:**
1. Verify `WHATSAPP_API_KEY` is correct (copy from Meta Business Manager)
2. Token may be expired (24-hour default expiration)
3. Generate a new system access token for longer validity

## Production Deployment

For production use:

1. **Use HTTPS**: Get SSL certificate (Let's Encrypt, AWS ACM, etc.)
2. **System Access Token**: Generate long-lived token in Meta Business Manager
3. **Monitor**: Log all webhook events for debugging
4. **Rate Limiting**: WhatsApp has message quotas - implement queueing if needed
5. **Error Handling**: Gracefully handle WhatsApp API errors
6. **Scaling**: For high volume, use message queue (Redis, RabbitMQ)

## Example: Full Flow

1. **Customer sends**: "bhai black shirt M available Islamabad mein kitna charge hoga?"

2. **Webhook receives** at `/api/whatsapp/webhook` (POST):
   ```json
   {
     "entry": [{
       "changes": [{
         "value": {
           "messages": [{
             "from": "923001234567",
             "type": "text",
             "text": {"body": "bhai black shirt M available Islamabad mein kitna charge hoga?"}
           }]
         }
       }]
     }]
   }
   ```

3. **Backend processes**:
   - Parses message via `WhatsAppWebhookHandler.parse_webhook_payload()`
   - Runs through ReplyPilot pipeline:
     - **Understand**: Intent=`availability+delivery`, Slots={product=shirt, size=M, city=Islamabad}
     - **Retrieve**: Finds black shirt in catalog, retrieves Islamabad delivery pricing
     - **Act**: Tool calls get `stock=7, price=2499, delivery=200`
     - **Generate**: Creates response "Jee bhai, black shirt M mein available hai 7 pieces. Price 2499 + 200 delivery = 2699 total"
     - **Verify**: Confirms all facts are correct (confidence=94%)
     - **Decide**: Auto-send (confidence >= 80% and low-risk)

4. **Backend sends** via `whatsapp_client.send_message()`:
   ```json
   {
     "messaging_product": "whatsapp",
     "to": "923001234567",
     "type": "text",
     "text": {
       "body": "Jee bhai, black shirt M mein available hai 7 pieces. Price 2499 + 200 delivery = 2699 total"
     }
   }
   ```

5. **Customer receives**: The verified, accurate response within 2-4 seconds!

---

## Next Steps

- Test with ngrok for development
- Deploy backend to production server with HTTPS
- Set up monitoring and logging
- Create WhatsApp templates for common responses
- Monitor message delivery and customer satisfaction

Questions? Check the logs and reach out!
