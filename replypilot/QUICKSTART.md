# ReplyPilot - Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Prerequisites
- Python 3.9+ 
- Node.js 18+
- An LLM API key (OpenAI or Anthropic)

### Step 1: Backend Setup

```bash
cd backend
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### Step 2: Configure Environment

```bash
# Copy and edit
cp .env.example .env

# In .env, add your API key:
LLM_API_KEY=sk-your-key-here
LLM_MODEL=gpt-4o-mini
LLM_PROVIDER=openai
```

### Step 3: Start Backend

```bash
python -m uvicorn app.main:app --reload --port 8000
```

**Output**: 
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

### Step 4: Frontend Setup (New Terminal)

```bash
cd frontend
npm install
npm run dev
```

**Output**:
```
  VITE v5.0.8  ready in 234 ms

  ➜  Local:   http://localhost:5173/
```

### Step 5: Open Browser

Go to: **http://localhost:5173**

## 🎮 Test the System

1. **Dashboard** - See metrics at a glance
2. **Customer Chat Simulator** - Type a message:
   ```
   bhai black wali shirt M available hai?
   ```
3. See the full AI pipeline visualization
4. Click **Approve & Send** or **Escalate**

## 📚 Example Messages to Try

```
# Availability
bhai black wali shirt M available hai?

# Price
iska price kya hai?

# Delivery
Islamabad delivery kitni hai?

# Payment
COD available hai?

# Order
2 black shirts M chahiye Islamabad mein

# Negotiation (Will escalate)
2 le raha hun 50% discount krdo

# Complaint (Will escalate)
refund chahiye ye size fit nahi aya
```

## 📁 Project Structure

```
backend/
  ├── app/main.py          # FastAPI server
  ├── app/api/             # 6 API routers
  ├── app/storage/         # JSON persistence
  ├── data/                # JSON data files
  └── requirements.txt

frontend/
  ├── src/pages/           # 6 UI pages
  ├── src/services/api.ts  # Axios client
  └── package.json
```

## 🔗 Important URLs

| Component | URL |
|-----------|-----|
| Frontend | http://localhost:5173 |
| Backend | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |
| API Playground | http://localhost:8000/redoc |

## 📋 API Endpoints

```
POST   /api/chat                    # Send customer message
POST   /api/chat/approve            # Approve & send response
POST   /api/chat/edit               # Edit & send response
POST   /api/chat/escalate           # Escalate to seller

GET    /api/products                # List products
POST   /api/products                # Create product
PUT    /api/products/{id}           # Update product
DELETE /api/products/{id}           # Delete product

GET    /api/policies                # Get policies
PUT    /api/policies                # Update policies

GET    /api/conversations           # List conversations
GET    /api/conversations/{id}      # Get conversation
GET    /api/conversations/status/{status}

GET    /api/orders                  # List orders
GET    /api/orders/{id}             # Get order
PUT    /api/orders/{id}/status      # Update status

GET    /api/dashboard/metrics       # Dashboard metrics
GET    /api/evaluation/metrics      # AI metrics
POST   /api/evaluation/run          # Run evaluation
```

## 🛠️ Troubleshooting

**Backend won't start?**
```bash
# Make sure port 8000 is free
netstat -ano | findstr :8000  # Windows
lsof -i :8000                 # macOS/Linux

# Or use different port
python -m uvicorn app.main:app --reload --port 8001
```

**Frontend won't start?**
```bash
# Clear node modules and reinstall
rm -rf node_modules package-lock.json
npm install
npm run dev
```

**API key error?**
- Make sure `.env` file exists in `backend/` directory
- API key is set correctly
- Try test first without LLM: check `/health` endpoint

**Data not persisting?**
```bash
# Check data folder exists
backend/data/
  ├── products.json
  ├── policies.json
  ├── conversations.json
  ├── orders.json
  └── feedback.json
```

## 📚 Documentation

- **README.md** - Full project documentation
- **API Schemas** - See http://localhost:8000/docs
- **Evaluation** - View AI metrics in Evaluation page

## 🎯 Next Steps

1. ✅ Backend & frontend running
2. 🔲 Test customer messages
3. 🔲 Implement intent classification (Phase 4)
4. 🔲 Add RAG/retrieval (Phase 5)
5. 🔲 Build evaluation metrics (Phase 11)

## 💡 Tips

- **Hot Reload**: Both frontend and backend auto-reload on file changes
- **API Docs**: Visit http://localhost:8000/docs for interactive API testing
- **Products**: Demo data has 10 fashion items (edit in `backend/data/products.json`)
- **Chat Simulator**: Try the full pipeline visualization in the UI

## 🐛 Reporting Issues

If something breaks:
1. Check terminal output for errors
2. Verify ports 5173 and 8000 are free
3. Ensure `.env` file has valid API key
4. Check JSON files in `backend/data/` are valid

---

**You're ready!** 🎉

Start with the **Customer Chat Simulator** to see the AI pipeline in action.
