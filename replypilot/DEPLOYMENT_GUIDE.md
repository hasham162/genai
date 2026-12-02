# ReplyPilot - Deployment & Next Steps

## ✅ What's Being Done Now

Your ReplyPilot backend is being deployed publicly so customers can reach it via WhatsApp.

---

## 🚀 Step 1: Deploy Backend with ngrok (5 minutes)

### **Option A: ngrok (Recommended for Demo)**

ngrok creates a public tunnel to your local backend instantly.

**Install ngrok** (if not already):
```bash
# Windows (Chocolatey)
choco install ngrok

# Or download: https://ngrok.com/download
```

**Start ngrok**:
```bash
ngrok http 8000
```

**You'll see**:
```
Forwarding    https://abc123def456.ngrok.io -> http://localhost:8000
```

✅ Your backend is now PUBLIC at: `https://abc123def456.ngrok.io`

**Copy this URL** - you'll need it next!

---

### **Option B: Deploy to Cloud (Production)**

For permanent deployment:
- **Heroku** (easiest): `heroku create app && git push heroku main`
- **AWS/GCP/Azure**: Container deployment
- **DigitalOcean**: VPS with Docker

For this guide, we'll use ngrok (Option A).

---

## 🔧 Step 2: Configure Meta/WhatsApp Webhook

### **What You Need**:
- Your ngrok URL (from above): `https://abc123def456.ngrok.io`
- WhatsApp API credentials (already in .env)

### **Steps**:

1. **Open Meta Business Manager**
   - https://business.facebook.com
   - Go to WhatsApp Business Account

2. **Configure Webhook**
   - Settings → Configuration
   - Find "Webhooks" section
   - Click "Configure"

3. **Fill in Details**:

   **Callback URL**:
   ```
   https://abc123def456.ngrok.io/api/whatsapp/webhook
   ```
   (Replace abc123def456 with YOUR ngrok URL)

   **Verify Token**:
   ```
   replypilot_webhook_token_2024
   ```

4. **Click "Verify and Save"**
   - Wait for verification (10-30 seconds)
   - Should show ✅ "Verified"

5. **Enable Events**
   - Check: ☑ messages
   - Check: ☑ message_status
   - Save

✅ Webhook configured!

---

## 🧪 Step 3: Test It Works

### **Test 1: Health Check**
```bash
curl https://abc123def456.ngrok.io/api/whatsapp/health
```

Expected:
```json
{
  "status": "healthy",
  "api_key_configured": true,
  "phone_number_id_configured": true,
  "message": "WhatsApp integration ready"
}
```

### **Test 2: Send Real Message**
1. Open WhatsApp on your phone
2. Send message to your business number
3. Wait 2-4 seconds
4. **You should get instant response!** ✅

---

## 📊 Step 4: Monitor & View Results

### **Backend Logs** (Terminal)
Watch for:
```
INFO: Processing WhatsApp message from +92300...
INFO: Message processed: availability query
INFO: Auto-sent response
```

### **Frontend Dashboard**
Open: http://localhost:5173
- Go to "Conversations" tab
- See all messages received
- View AI responses

---

## ⚠️ Important Notes

**ngrok (what we're using)**:
- ✅ Quick setup (5 min)
- ✅ Works immediately
- ⚠️ URL changes when you restart
- ⚠️ Temporary (not for production)

**Cloud deployment** (for production):
- ✅ Permanent URL
- ✅ Runs 24/7
- ⏱️ Takes longer to set up
- 💰 Monthly cost

---

## 🎯 Next: Share Your Chatbot

Once deployed and working:

1. **Test with friends**
   - Have them text your business number
   - See instant responses

2. **Monitor conversations**
   - Check frontend dashboard
   - Review auto-responses & escalations

3. **Share widely**
   - Post on social media
   - Add to website
   - Tell customers

---

## ✅ Checklist

- [ ] Backend running: `python -m uvicorn app.main:app --reload --port 8000`
- [ ] ngrok installed
- [ ] ngrok running: `ngrok http 8000`
- [ ] ngrok URL copied
- [ ] Meta webhook configured with ngrok URL
- [ ] Webhook verified (green checkmark)
- [ ] Events enabled (messages checked)
- [ ] Health check passes
- [ ] Received test WhatsApp message
- [ ] Got response back
- [ ] ✅ **Live!**

---

That's it! Your chatbot is deployed and live! 🎉

**Next**: See submission materials below.
