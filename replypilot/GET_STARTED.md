# 🚀 ReplyPilot - GET STARTED NOW

## 60 Seconds to Running Demo

### Step 1: Backend (20 seconds)

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Step 2: Configure (.env.example exists)

```bash
# Edit backend/.env or use defaults for demo
# Just make sure LLM_API_KEY is set (or demo with errors is fine)
```

### Step 3: Start Backend (Terminal 1)

```bash
cd backend
python -m uvicorn app.main:app --reload --port 8000
```

Expected output:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

### Step 4: Frontend (Terminal 2)

```bash
cd frontend
npm install  # (if not done)
npm run dev
```

Expected output:
```
  VITE v5.0.8  ready in 234 ms
  ➜  Local:   http://localhost:5173/
```

### Step 5: Visit Browser

Open: **http://localhost:5173**

---

## 🎮 Test It

1. Click "Customer Chat Simulator" (left sidebar)
2. Type: `bhai black wali shirt M available hai?`
3. Click "Send"
4. Watch the full AI pipeline:
   - Understanding (intent, language, slots)
   - Retrieved information
   - Tool results
   - Generated response
   - Verification results
   - Final decision (auto-send/approval/escalate)
5. Click "Approve & Send" or "Escalate"

---

## 📱 What You're Seeing

The **complete 7-stage AI pipeline** in one place:

```
Stage 1: Understand
├─ Intent: availability
├─ Product: black shirt
├─ Size: M
└─ Language: roman_urdu_english

Stage 2: Retrieve
└─ Found: Classic Black Shirt - PKR 2499

Stage 3: Tools
└─ Stock check: 7 available

Stage 4: Generate
└─ "Jee bhai, available hai!"

Stage 5: Verify
├─ Supported: Yes
├─ Confidence: 94%
└─ Verified facts: ["Stock verified"]

Stage 6-7: Decide
├─ Risk: low
├─ Confidence: 94%
└─ Decision: AUTO-SEND
```

---

## 🎯 Try These Messages

| Message | Expected Result |
|---------|-----------------|
| `"bhai black wali shirt M available hai?"` | Auto-send (high confidence) |
| `"iska price kya hai?"` | Auto-send (simple query) |
| `"Islamabad delivery kitni hai?"` | Auto-send (delivery info) |
| `"2 black shirts M chahiye Islamabad"` | Approval-required (order) |
| `"2 le raha hun 50% discount krdo"` | Escalated (negotiation - high risk) |
| `"refund chahiye"` | Escalated (complaint - high risk) |

---

## 🛠️ Tech Stack

**Backend**
- Python 3.9+
- FastAPI
- OpenAI/Anthropic API
- 21 endpoints, full pipeline

**Frontend**
- React 18
- TypeScript
- Vite
- Tailwind CSS
- 6 pages, full UI

**Storage**
- JSON files (local)
- No database needed
- Auto-persists

---

## 📊 Dashboard

After running, explore these pages:

1. **Dashboard** - Metrics & overview
2. **Customer Chat Simulator** - See pipeline in action
3. **Catalog** - View 10 demo products
4. **Policies** - See store policies
5. **Orders** - Track orders
6. **Evaluation** - AI metrics (target vs actual)

---

## ⚙️ Configuration

### For Better LLM Results

Edit `backend/.env`:

```bash
# Using OpenAI
LLM_API_KEY=sk-your-openai-key
LLM_MODEL=gpt-4o-mini
LLM_PROVIDER=openai

# Or using Anthropic
LLM_API_KEY=sk-ant-your-claude-key
LLM_MODEL=claude-3-5-sonnet-20241022
LLM_PROVIDER=anthropic
```

### For Demo Mode (No LLM Needed)

Just leave default `.env` and system uses fallback classifiers. Works but less accurate.

---

## 🐛 Troubleshooting

### Backend won't start?
```bash
# Check if port 8000 is free
netstat -ano | findstr :8000

# Or use different port
python -m uvicorn app.main:app --reload --port 8001
```

### Frontend won't load?
```bash
# Clear cache
rm -rf node_modules package-lock.json
npm install
npm run dev
```

### No LLM responses?
- Check `.env` has valid API key
- System falls back to keyword classifier (less accurate)
- Fallback always works, just less intelligent

### Data not saving?
- Check `backend/data/` folder exists
- Should have 5 JSON files automatically created
- Check folder permissions

---

## 🌟 Key Features Working

✅ **Code-Mixed Understanding** - Understands Roman Urdu + English
✅ **Smart Retrieval** - Finds relevant products and policies
✅ **Tool Integration** - Checks stock, prices, delivery
✅ **Response Generation** - Creates natural language responses
✅ **Verification** - Checks facts against source data
✅ **Risk Assessment** - Detects high-risk cases
✅ **Safe Escalation** - Routes to seller when needed
✅ **Confidence Scoring** - Knows when it's uncertain
✅ **Language Mirroring** - Responds in customer's language
✅ **Full Pipeline** - 7 stages working together

---

## 📚 Documentation

| File | For |
|------|-----|
| README.md | Complete guide |
| QUICKSTART.md | Installation help |
| IMPLEMENTATION_COMPLETE.md | What was built |
| CONTRIBUTING.md | Code standards |
| ROADMAP.md | Phase breakdown |

Also: **API Docs** at http://localhost:8000/docs (interactive)

---

## 🎓 Code Examples

### Call Chat API

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "bhai black wali shirt M available hai?"
  }'
```

### Response Includes

```json
{
  "intent": "availability",
  "decision": "auto_send",
  "confidence": 0.94,
  "ai_draft": "Jee bhai, available hai!",
  "verification": {
    "supported": true,
    "unsupported_claims": []
  }
}
```

---

## 🚨 Common Issues

| Issue | Solution |
|-------|----------|
| ModuleNotFoundError | Run `pip install -r requirements.txt` |
| Port already in use | Use `--port 8001` or kill process on 8000 |
| npm ERR | Delete `node_modules`, run `npm install` |
| Blank /docs page | Backend fully started? Check terminal |
| No LLM responses | Add API key to `.env` or use fallback |

---

## ✨ What's Happening

When you send a message:

1. **Frontend** sends to backend via HTTP
2. **Pipeline** processes 7 stages (3-4 seconds)
3. **Backend** sends response with full reasoning
4. **Frontend** displays the entire pipeline visualization
5. **Seller** can approve, edit, or escalate
6. **System** learns from seller feedback

---

## 🎯 Next Steps

### Quick Demo (5 min)
1. ✅ Follow the 60-second setup above
2. Send example messages
3. See pipeline in action

### Explore (15 min)
1. Try different messages
2. Navigate dashboard
3. Check product catalog
4. View policies

### Customize (1-2 hours)
1. Edit `backend/data/products.json` - add your products
2. Edit `backend/data/policies.json` - your policies
3. Adjust thresholds in `backend/app/services/pipeline.py`
4. Modify UI in `frontend/src/pages/`

### Deploy (varies)
1. Add Docker support
2. Deploy to cloud
3. Connect to WhatsApp/Instagram
4. Set up production monitoring

---

## 🎉 You're All Set!

Everything is built, documented, and ready to run.

**Next command**: Follow the 60-second setup above! 👆

---

## 💡 Pro Tips

- **API Docs**: Visit http://localhost:8000/docs while backend is running
- **React DevTools**: Install React DevTools browser extension
- **Hot Reload**: Both backend and frontend auto-reload on file changes
- **Logs**: Check terminal output for detailed pipeline execution
- **Test Data**: 25 test messages in `backend/evaluation/test_messages.json`

---

**Version**: 1.0.0
**Status**: ✅ Ready to Use
**Time to Deployment**: 1 day with LLM API key

**Let's go!** 🚀
