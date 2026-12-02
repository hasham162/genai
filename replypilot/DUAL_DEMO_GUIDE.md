# ReplyPilot: Dual Demo Guide (Simulator + Real WhatsApp)

## Goal
Show judges BOTH:
1. **Chat Simulator** - Controlled, full pipeline visualization
2. **Real WhatsApp** - Live customer interaction

---

## 🔑 KEY ANSWER: Webhook Management

### **Important Question: "Do I need a new webhook every time I demo?"**

**Answer: NO** ✅

**Here's how it works**:

1. **Configure webhook ONCE** in Meta (5 min setup)
2. **Keep it configured** (doesn't expire)
3. **Every time you demo**:
   - Start ngrok (new terminal): `ngrok http 8000`
   - Get NEW ngrok URL
   - **UPDATE webhook URL in Meta** (2-3 min)
   - Test with WhatsApp message
   - Done!

**You DON'T need to reconfigure webhook settings** - just update the URL.

---

## 📋 TIMELINE FOR JUDGES

**Total Demo Time: 10 minutes**

```
Part 1: Chat Simulator      (4 min)  - Show full pipeline visually
Part 2: Real WhatsApp       (3 min)  - Show live customer interaction
Part 3: Explanation         (2 min)  - Explain what we saw
Part 4: Answer Questions    (varies)
```

---

## 🎬 PART 1: CHAT SIMULATOR DEMO (4 minutes)

### Setup (Before judges arrive):
```bash
# Terminal 1: Start backend
python -m uvicorn app.main:app --reload --port 8000

# Terminal 2: Start frontend
cd frontend
npm run dev

# Terminal 3: Start ngrok (you'll get URL here)
ngrok http 8000
```

Keep all 3 running throughout demo.

### Demo Script (What you show):

**[1] Open Browser**
```
Point to: http://localhost:5173
Show: Chat Simulator page
```

**[2] Send Message**
```
Type in chat box: "bhai black shirt M available hai?"
Click Send
Point out: "Watch the pipeline process in real-time"
```

**[3] Walk Through Stages**
```
Show Understanding box:
  - Intent: availability
  - Language: roman_urdu
  - Slots: product=shirt, size=M

Show Retrieved Information:
  - Found 1 product: Classic Black Shirt
  - Relevance: 92%

Show Tool Results:
  - Stock check: 7 available ✅
  - Price lookup: 2499 PKR ✅

Show AI Draft:
  - Response: "Jee bhai, available hai! 7 pieces, 2699 total"

Show Verification:
  - Supported: Yes ✅
  - Confidence: 94%

Show Decision:
  - AUTO_SEND (green) - safe to send automatically
```

**[4] Send Another Message (Escalation Example)**
```
Type: "product damaged hai, refund chahiye"
Click Send

Show Decision box:
  - ESCALATED (red/orange)
  - Reason: High-risk intent (complaint + refund)
  - "This goes to seller, never auto-sent"
```

**[5] Show Dashboard**
```
Go to: Conversations tab
Show: Both messages you just sent
  - First: Auto-sent ✅
  - Second: Escalated ⚠️
Show: Statistics at top
```

**[Talking Points During This]**:
- "This 7-stage pipeline happens in 2-4 seconds"
- "Every response is verified against our database"
- "If we're not confident (< 50%), we escalate"
- "Complaints and refunds always go to seller"

---

## 📱 PART 2: REAL WHATSAPP DEMO (3 minutes)

### Pre-Demo Setup (Do THIS Before Judges Arrive)

**Step 1: Configure Webhook (First time only)**

1. Open Meta Business Manager: https://business.facebook.com
2. Go to WhatsApp Business Account → Settings → Configuration
3. Find Webhooks section
4. Click "Configure"
5. Note down:
   - Callback URL field (will fill next)
   - Verify Token field: `replypilot_webhook_token_2024`

**Keep this page OPEN during demo**

---

### During Demo: 5-Minute Setup

**[Start of Demo Part 2]**
Point to judges: "Now let me show you real WhatsApp integration"

**Step 1: Get ngrok URL (30 seconds)**
```
Point to Terminal 3 (ngrok running):
"You see that URL? https://abc123def456.ngrok.io"
"That's our backend, now publicly accessible"
"Each time I restart ngrok, this changes"
```

**Step 2: Update Webhook URL (2 minutes)**
```
In Meta Business Manager (already open):
Paste in Callback URL field:
  https://abc123def456.ngrok.io/api/whatsapp/webhook

(where abc123def456 is YOUR ngrok URL from above)

Verify Token field: replypilot_webhook_token_2024

Click "Verify and Save"
Wait for: Green checkmark / "Verified" message
```

**Step 3: Send Real Message (30 seconds)**
```
Say to judges: "Now I'll send a message from my phone to our business number"

Send WhatsApp message to business number:
  "bhai black shirt M available hai?"

Wait: 2-4 seconds

Say: "Watch..."
[Response arrives in real WhatsApp]

Show response on your phone:
  "Jee bhai, available hai! 7 pieces. 2699 total"

Say: "Real customer got instant response!"
```

**Step 4: Show Backend Processing (1 minute)**
```
Point to Terminal 1 (backend logs):
"Look at the logs while this happened"

Show:
  INFO: Processing WhatsApp message from +92300...
  INFO: Intent: availability, Confidence: 94%
  INFO: Auto-sent response

Say: "Same 7-stage pipeline, now on real WhatsApp"
```

---

## ⚠️ IMPORTANT NOTES

### **ngrok URL Changes Every Time**

**This is normal**:
```
Time 1: ngrok http 8000  → https://abc123.ngrok.io
Time 2: restart → https://def456.ngrok.io (DIFFERENT)
```

**What you do**:
- Every time you restart ngrok (or if it disconnects)
- Get new URL from ngrok
- Update webhook URL in Meta (2 min)
- That's it!

### **Webhook Stays Configured**

**Good news**:
- Configure once: Yes
- Keep it forever: Yes
- Just update URL each demo: Yes
- No need to verify token again: Yes (unless you change it)

### **Reusing for Multiple Demos**

**Scenario: You demo 3 times**

Demo 1:
1. Start ngrok (get URL1)
2. Configure webhook (first time, full setup)
3. Send real message ✅

Demo 2 (later that day):
1. Start ngrok (get URL2 - DIFFERENT)
2. Update webhook URL in Meta (just change the URL field)
3. Save
4. Send real message ✅

Demo 3:
1. Start ngrok (get URL3 - DIFFERENT)
2. Update webhook URL in Meta
3. Save
4. Send real message ✅

**Total setup time for Demo 2 & 3: ~3-4 minutes each**

---

## 🎤 WHAT TO SAY DURING DEMO

### Chat Simulator Part:
> "This is our chat simulator - it shows the entire 7-stage pipeline in real-time. When a customer sends 'bhai black shirt M available hai?', we:
> 1. Understand their intent (they want availability)
> 2. Retrieve the product from our catalog
> 3. Use tools to get real stock and price
> 4. Generate a response in their language style
> 5. Verify every fact against our database
> 6. Decide: confidence 94%, so we auto-send
> 
> All in 2-4 seconds. Notice the second message - it's a complaint about a damaged product and refund request. This is high-risk, so it's automatically escalated to the seller."

### Real WhatsApp Part:
> "Now let's see this same system handle a real customer message on WhatsApp. I'll send a message from my phone to our business number. The backend receives it, processes through the same pipeline, and sends back an instant response.
>
> Notice the logs - same processing steps. This runs 24/7, so customers get answers even if the seller is sleeping.
>
> The key innovation here is that we understand Roman Urdu mixed with English - most chatbots can't do that. And every response is verified against real data - no hallucinated prices or false stock claims."

---

## 📋 JUDGES' EXPERIENCE

What they'll see:

**Simulator Demo**:
- ✅ Full 7-stage pipeline in action
- ✅ Language understanding (Roman Urdu)
- ✅ Fact verification happening
- ✅ Escalation logic (complaints escalated)
- ✅ Dashboard showing all conversations

**Real WhatsApp Demo**:
- ✅ Actual WhatsApp message received
- ✅ Actual instant response sent
- ✅ Same processing in backend logs
- ✅ System working 24/7 automatically

**Combined Impact**:
> "This isn't just a simulator - it's a real, deployed AI system handling actual customer messages."

---

## 🔧 PRACTICAL SETUP CHECKLIST

### BEFORE Demo Day:

- [ ] Ensure WhatsApp Business Account exists
- [ ] Have Phone Number ID and Business Account ID
- [ ] Have API Access Token in .env
- [ ] Test backend locally works
- [ ] Test Chat Simulator works
- [ ] Install ngrok
- [ ] Have Meta Business Manager open/ready
- [ ] Have phone with WhatsApp ready
- [ ] Know your business number by heart

### Demo Day:

- [ ] Start Terminal 1: Backend
- [ ] Start Terminal 2: Frontend
- [ ] Start Terminal 3: ngrok
- [ ] Keep all 3 terminals VISIBLE during demo
- [ ] Open http://localhost:5173 in browser
- [ ] Have Meta Business Manager open in another tab
- [ ] Have phone ready (WhatsApp open to business number)
- [ ] Do a quick health check: `curl https://your-url/api/whatsapp/health`

### During Demo:

- [ ] Show Chat Simulator first (4 min) - safe, controlled
- [ ] Update webhook URL in Meta (2 min)
- [ ] Send real WhatsApp message (30 sec)
- [ ] Show instant response (30 sec)
- [ ] Show backend logs (1 min)
- [ ] Answer questions

---

## 🎯 TIMING BREAKDOWN

| Activity | Time | What You're Doing |
|----------|------|-------------------|
| Chat Simulator intro | 30 sec | Show simulator interface |
| Send 1st message | 30 sec | Type and send |
| Walk through stages | 2 min | Explain each part of pipeline |
| Send 2nd message | 30 sec | Type and send (escalation example) |
| Show dashboard | 30 sec | Show conversations |
| Transition to WhatsApp | 1 min | Explain what's about to happen |
| Update webhook URL | 2 min | Modify Meta settings |
| Send real message | 30 sec | From your phone |
| Show response | 30 sec | On your phone |
| Show backend logs | 1 min | Explain what happened |
| **TOTAL** | **~10 min** | |

---

## 🚨 TROUBLESHOOTING DURING DEMO

### "No response from WhatsApp"
1. Check backend is running (Terminal 1)
2. Check ngrok is still running (Terminal 3)
3. Check webhook is verified in Meta (should be green)
4. Check events are enabled (messages checkbox)
5. Try again

### "Webhook shows as not verified"
1. Copy ngrok URL carefully (no typos)
2. Make sure it's the HTTPS one (not HTTP)
3. Make sure token matches exactly
4. Click Verify and Save
5. Wait 10-15 seconds

### "ngrok URL doesn't work in webhook"
1. Stop ngrok, start again
2. Get new URL
3. Update webhook URL in Meta
4. Click Save
5. Test with health check first

### "ngrok keeps disconnecting"
1. Upgrade to paid ngrok (optional, for stability)
2. Or restart it quickly (get new URL, update Meta)
3. Or have backup plan: use Cloud deployment instead

---

## 💡 BACKUP PLAN (If WhatsApp Demo Fails)

If real WhatsApp doesn't work during demo:

**Option 1: Pre-recorded Demo**
- Record yourself sending real WhatsApp message beforehand
- Play video during presentation
- "Here's what happens..." (show recording)

**Option 2: Simulator Only**
- Stick with Chat Simulator (still very impressive)
- "In production, this connects to real WhatsApp"
- Show webhook code/diagram

**Option 3: Simulate Webhook**
- Use test script to simulate WhatsApp message
- Same result as real, but controlled
- `bash test_whatsapp_commands.sh`

**You'll be fine either way** - Chat Simulator alone is excellent demo.

---

## 📸 HOW TO PREPARE

### Practice Flow (Do This Day Before):

1. Start all 3 terminals
2. Run Chat Simulator demo (4 min)
3. Update webhook in Meta (2 min)
4. Send real WhatsApp message
5. Get response
6. Show logs
7. Total: 10-15 minutes

**Do this 2-3 times so you're smooth**

---

## ✅ You're Ready!

You can now:
- ✅ Show controlled Chat Simulator (safe, impressive)
- ✅ Show real WhatsApp integration (wow factor)
- ✅ Explain how the system works
- ✅ Handle webhook URL updates efficiently
- ✅ Adapt if something goes wrong

**Total setup per demo**: ~5 minutes (after first time)
**Demo time**: ~10 minutes
**Total**: ~15 minutes

**Judges will be impressed!** 🚀

---

## Final Tips

1. **Keep it smooth**: Practice beforehand
2. **Show logs**: Let judges see processing happening
3. **Explain language**: Point out "bhai" and mixed language
4. **Show verification**: "Notice - every price is verified"
5. **Show escalation**: "This complaint goes to seller automatically"
6. **End with dashboard**: Show all conversations tracked

Good luck! 🎉
