# Make ReplyPilot Chatbot Accessible via WhatsApp

## Goal
Make your ReplyPilot chatbot accessible so anyone can send WhatsApp messages to your business number and get instant AI responses.

## Prerequisites
- ✅ WhatsApp Business Account (you said you have a number)
- ✅ ReplyPilot backend running
- ✅ WhatsApp API credentials in .env

---

## Step 1: Get Your Business Number

**You mentioned you have a number.** What you need:

1. **Phone Number** (the one customers will text)
   - Format: +92XXXXXXXXXX (for Pakistan)
   - Must be verified in Meta Business Manager

2. **Phone Number ID** 
   - Go to Meta Business Manager
   - Navigate to WhatsApp Business Account
   - Under "Phone numbers" section
   - Copy the "Phone Number ID"

3. **Business Account ID**
   - Also in WhatsApp settings
   - Copy the "Business Account ID"

4. **API Access Token**
   - In Meta Business Manager
   - Settings → API Access
   - Generate or copy existing token

**Add these to .env** (if not already):
```env
WHATSAPP_API_KEY=your-api-token
WHATSAPP_PHONE_NUMBER_ID=your-phone-id
WHATSAPP_BUSINESS_ACCOUNT_ID=your-business-id
WHATSAPP_WEBHOOK_VERIFY_TOKEN=replypilot_webhook_token_2024
```

---

## Step 2: Expose Your Backend to Internet

Your backend needs to be publicly accessible with HTTPS. Choose ONE method:

### **Option A: ngrok (Easiest for Testing)**

**What it does**: Creates a public tunnel to your local backend

**Install ngrok**:
```bash
# Windows (using Chocolatey)
choco install ngrok

# Or download from: https://ngrok.com/download
```

**Start ngrok**:
```bash
ngrok http 8000
```

**You'll see**:
```
Session Status    online
Forwarding        https://abc123def456.ngrok.io -> http://localhost:8000
```

**Copy your URL**: `https://abc123def456.ngrok.io`

✅ **Your backend is now public at this URL!**
⚠️ Note: URL changes each time you restart ngrok

---

### **Option B: Deploy to Cloud (Best for Production)**

Choose one cloud provider:

#### **1. Heroku** (Easiest)
```bash
# Install Heroku CLI
npm install -g heroku

# Login
heroku login

# Create app
heroku create your-app-name

# Deploy
git push heroku main

# Get your URL
heroku apps:info your-app-name
# URL will be: https://your-app-name.herokuapp.com
```

#### **2. AWS Lambda** (Scalable)
- Use AWS Lambda + API Gateway
- Create HTTPS endpoint
- Deploy FastAPI via Zappa

#### **3. DigitalOcean** (Good balance)
- Create droplet
- Install Docker
- Deploy container
- Get public IP/domain

#### **4. Google Cloud / Azure** (Enterprise)
- Cloud Run (Google)
- App Service (Azure)
- Both provide HTTPS automatically

---

## Step 3: Configure Webhook in Meta Business Manager

**You now have**:
- ✅ Public URL (from ngrok or cloud)
- ✅ WhatsApp API credentials
- ✅ Backend running

**Next: Tell Meta where to send messages**

1. **Open Meta Business Manager**
   - Go to your WhatsApp Business Account
   - Settings → Configuration

2. **Add Webhook**
   - Find "Webhooks" section
   - Click "Configure"

3. **Fill in Webhook Details**

   **Callback URL**:
   ```
   https://your-public-url.com/api/whatsapp/webhook
   ```
   Replace `your-public-url.com` with:
   - If using ngrok: `abc123def456.ngrok.io`
   - If using cloud: your deployed domain

   **Verify Token**:
   ```
   replypilot_webhook_token_2024
   ```
   (Must match `WHATSAPP_WEBHOOK_VERIFY_TOKEN` in .env)

4. **Click "Verify and Save"**
   - Meta will send a verification request
   - ReplyPilot will respond with the token
   - If successful, you're set up! ✅

---

## Step 4: Enable Webhook Events

After verification, enable the events you want to receive:

**Minimum Required**:
- ✅ **messages** - Incoming customer messages
- ✅ **message_status** - Delivery/read receipts (optional)

**How to enable**:
1. In Webhooks configuration
2. Find "Subscribe to these events"
3. Check the boxes for events you want
4. Save

---

## Step 5: Test It Works

### **Test 1: Check Health**
```bash
curl https://your-public-url/api/whatsapp/health
```

Expected: `"status": "healthy"`

### **Test 2: Send a Test Message**

If you have a WhatsApp number to test with:
```bash
curl -X POST https://your-public-url/api/whatsapp/send \
  -H "Content-Type: application/json" \
  -d '{
    "recipient_phone": "+923001234567",
    "message_text": "Test from ReplyPilot"
  }'
```

### **Test 3: Send a Real WhatsApp Message**

1. Open WhatsApp on your phone
2. Send a message to your business number
3. ReplyPilot should:
   - Receive the message
   - Process it through the AI pipeline
   - Send back an auto-response (or escalate if risky)

✅ **If you get a response, it's working!**

---

## Step 6: Handle Different Message Types

Your chatbot now understands:

### **Auto-Responses** ✅
- "bhai black shirt M available hai?" → Stock check
- "kitni delivery time?" → Delivery info
- "price?" → Price information
- Generic questions → AI-generated response

### **Escalated Messages** ⚠️
- "product damaged" → Sent to seller
- "refund chahiye" → Sent to seller
- "50% discount" → Sent to seller
- Low confidence messages → Sent to seller

### **Language Support** 🌍
- Roman Urdu: "bhai shirt available hai?"
- English: "Is the shirt available?"
- Mixed: "bhai is shirt available?"

---

## Step 7: Monitor & Optimize

### **Watch Messages Come In**
1. Check **backend logs** for each incoming message
2. View **frontend conversations** at http://localhost:5173
3. See **auto-responses vs escalations**

### **Backend Logs** (while running):
```bash
python -m uvicorn app.main:app --reload --port 8000
```

Watch for lines like:
```
INFO:app.api.whatsapp:Processing WhatsApp message from +923001234567
INFO:app.services.pipeline:Message processed successfully
INFO:app.ai.verifier:Verification confidence: 94%
INFO:app.api.whatsapp:Auto-sent response to +923001234567
```

### **Frontend Dashboard** (http://localhost:5173):
- **Conversations** tab: See all messages & responses
- **Dashboard** tab: View statistics
- **Orders** tab: See captured orders

---

## Complete Setup Checklist

- [ ] Have WhatsApp Business Account & number
- [ ] Have Phone Number ID and Business Account ID
- [ ] Have API Access Token
- [ ] Added credentials to `.env`
- [ ] Backend is running (`python -m uvicorn app.main:app --reload --port 8000`)
- [ ] Exposed backend publicly (ngrok or cloud)
- [ ] Configured webhook in Meta Business Manager
- [ ] Webhook verification successful
- [ ] Enabled message events
- [ ] Tested sending message to business number
- [ ] ✅ **Chatbot is now live!**

---

## FAQ

### "How do customers find my business number?"

Customers text your WhatsApp Business Account number directly:
- Share it on your website
- Share it on Instagram/Facebook
- Share in your profile
- Tell people directly

Once they have the number, they can send messages anytime!

### "Can I test without real phone number?"

Yes! Two ways:

1. **Webhook Simulation** (Test the backend):
   ```bash
   curl -X POST https://your-url/api/whatsapp/webhook \
     -H "Content-Type: application/json" \
     -d '{webhook payload}'
   ```
   See: `HOW_TO_TEST_WHATSAPP.txt`

2. **WhatsApp Web** (Test as a user):
   - Open WhatsApp Web
   - Add your business number to contacts
   - Send a message
   - See instant response!

### "How do I see who sent each message?"

In frontend conversations:
- Sender name and phone number displayed
- Message content
- AI response generated
- Decision (auto-send or escalated)

Data also saved in `backend/data/conversations.json`

### "Can I modify responses before sending?"

**Currently**: Auto-responses send automatically (if confidence >= 80%)

**To require approval**:
- Edit `app/services/pipeline.py`
- Lower the auto-send threshold from 0.80 to higher (e.g., 0.95)
- Requires seller approval for more messages

### "What happens if I restart ngrok?"

URL changes every time. You'll need to:
1. Get new ngrok URL
2. Update webhook URL in Meta Business Manager
3. Test again

**For production**: Use cloud deployment instead (URL stays same)

### "How do I make it permanent?"

Move from ngrok to cloud:
1. Deploy to Heroku, AWS, Google Cloud, etc.
2. Use permanent domain/URL
3. Update webhook URL once
4. Leave running 24/7

---

## Next Steps

1. **Immediate** (Now):
   - Have your WhatsApp Business Account number ready
   - Get your Phone Number ID and credentials
   - Add to .env

2. **This Hour**:
   - Start ngrok (or deploy to cloud)
   - Configure webhook in Meta
   - Test with one message

3. **This Week**:
   - Share number with friends/family
   - Get feedback on responses
   - Fine-tune escalation rules if needed

4. **Production**:
   - Deploy to permanent cloud service
   - Share widely
   - Monitor and optimize

---

## Support & Troubleshooting

### "Webhook verification failed"
- Check callback URL is correct (must start with https://)
- Check WHATSAPP_WEBHOOK_VERIFY_TOKEN matches
- Check backend is running and accessible
- Restart backend

### "Messages not being received"
- Check webhook is verified in Meta
- Check events are enabled (messages checkbox)
- Check backend is public and accessible
- Monitor ngrok logs: http://127.0.0.1:4040

### "Responses not being sent"
- Check API key is valid
- Check phone number format (+country code)
- Check rate limits (WhatsApp has daily quotas)
- Check backend logs for errors

### "ngrok URL keeps changing"
- Use paid ngrok account for static URL
- Or deploy to permanent cloud service

---

## You're Ready!

Your ReplyPilot chatbot can now:
- ✅ Receive customer messages via WhatsApp
- ✅ Understand Roman Urdu, English, and mixed language
- ✅ Process through 7-stage AI pipeline
- ✅ Send instant responses (or escalate to seller)
- ✅ Handle high volumes automatically

**Next action**: Set up your webhook and test with a real message! 🚀

---

## Quick Setup Command Reference

```bash
# 1. Make sure .env has credentials
nano backend/.env  # Check WHATSAPP_* variables

# 2. Start backend
cd backend
python -m uvicorn app.main:app --reload --port 8000

# 3. Start ngrok (in another terminal)
ngrok http 8000

# 4. Configure webhook in Meta with ngrok URL
# https://abc123.ngrok.io/api/whatsapp/webhook

# 5. Test health
curl https://abc123.ngrok.io/api/whatsapp/health

# 6. Send WhatsApp message to your business number
# ReplyPilot will respond automatically!

# 7. Monitor
# - Backend logs in this terminal
# - Frontend at http://localhost:5173
```

That's it! You're live! 🎉
