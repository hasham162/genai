# ReplyPilot

**AI-powered replies for your everyday customer chats.**

ReplyPilot is a Generative AI customer-chat copilot for Pakistani online sellers. It understands code-mixed messages (Roman Urdu, Urdu+English, English), retrieves information from the seller's catalog and policies, generates contextual responses, verifies them against source data, and either auto-sends, requests seller approval, or escalates to the seller.

## Key Features

- **Code-Mixed Understanding**: Processes Roman Urdu, Urdu+English, and English messages
- **Grounded Generation**: All responses verified against seller data (prices, stock, policies)
- **Tool Use**: Stock checks, delivery fee calculation, order creation, escalation
- **Response Verification**: Ensures no fabricated prices, stock, or policy claims
- **Confidence-Based Escalation**: Low-confidence or high-risk cases go to seller
- **Seller Console**: Manage catalog, policies, orders, approve/edit AI responses
- **Evaluation Dashboard**: View intent classification, slot extraction, retrieval, grounding metrics
- **Simulated Chat**: Demo customer conversations without WhatsApp integration

## Architecture

```
Customer Message (Code-Mixed)
    ↓
Understand (Intent & Slots)
    ↓
Normalize (Roman Urdu)
    ↓
Retrieve (RAG - Catalog & Policies)
    ↓
Act with Tools (Stock, Price, Delivery, Order)
    ↓
Generate Response (Mirror Language Style)
    ↓
Verify (Check Factual Claims)
    ↓
Risk Assessment (Confidence & Safety)
    ↓
Decision (Auto-Send / Approval / Escalate)
```

## Technology Stack

**Frontend**
- React 18 + TypeScript
- Vite
- Tailwind CSS
- TanStack Query

**Backend**
- Python 3.9+
- FastAPI
- Pydantic
- OpenAI API (or Anthropic Claude)

**Storage**
- JSON files (no external database)

## Installation

### Prerequisites

- **Node.js** 18+ (for frontend)
- **Python** 3.9+ (for backend)
- **OpenAI API key** or **Anthropic API key**

### 1. Clone & Setup Project

```bash
cd replypilot
```

### 2. Frontend Setup

```bash
cd frontend
npm install
```

### 3. Backend Setup

```bash
cd ../backend
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 4. Environment Configuration

```bash
# In the backend directory
cp ../.env.example .env
# Edit .env with your LLM API key and model
```

Example `.env`:
```
LLM_API_KEY=sk-...
LLM_MODEL=gpt-4o-mini
LLM_PROVIDER=openai
EMBEDDING_MODEL=text-embedding-3-small
BACKEND_PORT=8000
ENVIRONMENT=development
```

## Running the Application

### Start Backend (Terminal 1)

```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
python -m uvicorn app.main:app --reload --port 8000
```

Backend will run at: `http://localhost:8000`
API docs: `http://localhost:8000/docs`

### Start Frontend (Terminal 2)

```bash
cd frontend
npm run dev
```

Frontend will run at: `http://localhost:5173`

## Demo Data

The application includes a fictional Pakistani fashion store with:

**10 sample products** (Classic Black Shirt, White Formal Shirt, Summer Kurta, etc.)
**Complete policies** (delivery charges by city, payment methods, return policy)
**30+ test messages** for evaluation

Data files:
- `backend/data/products.json` - Product catalog
- `backend/data/policies.json` - Store policies
- `backend/data/conversations.json` - Customer conversations
- `backend/data/orders.json` - Order history
- `backend/data/feedback.json` - Seller-edited responses

## Usage

### Seller Console

1. **Dashboard**: View total conversations, pending approvals, auto-sent replies, escalated cases
2. **Inbox**: Browse customer messages with AI intent detection, generated responses, confidence scores
3. **Customer Chat Simulator**: Type a customer message and see the full AI pipeline in action
4. **Catalog**: View, add, edit products (prices, stock, sizes, colors)
5. **Policies**: Manage delivery charges, payment methods, return/refund policies
6. **Orders**: Track customer orders and status
7. **AI Evaluation**: View metrics dashboard (Intent F1, Slot EM, Retrieval Recall, Grounding %)

### Customer Chat Simulator

Example interactions:

```
Customer: bhai black wali shirt M available hai?
ReplyPilot: Jee bhai, black wali shirt M size mein available hai 😊

Customer: 2 black shirts M chahiye Islamabad mein
ReplyPilot: [Creates order, requires seller approval]

Customer: 2 le raha hun 50% discount krdo
ReplyPilot: [Escalates - Price negotiation requires seller approval]
```

## AI Pipeline Stages

### 1. Understanding
- Extract intent (price, availability, delivery, payment, order, complaint, refund, negotiation, other)
- Extract slots (product, size, quantity, city, color)
- Identify language style (roman_urdu, roman_urdu_english, english, mixed)

### 2. Normalization
- Normalize Roman Urdu spelling variations
- Preserve original message for generation
- Internal representation for classification/retrieval

### 3. Retrieval (RAG)
- Dense embedding retrieval for catalog/policies
- Hybrid retrieval with keyword matching
- Return relevant products, prices, policies with source IDs

### 4. Tool Use
- `get_product()` - Look up product details
- `get_stock()` - Check availability for size
- `get_price()` - Get current price
- `calculate_delivery_fee()` - Look up delivery charge by city
- `create_order()` - Create structured order
- `escalate_to_seller()` - Mark for seller review

### 5. Generation
- Generate response based on:
  - Customer message
  - Intent & slots
  - Retrieved information
  - Tool results
  - Seller-approved examples (few-shot)
- Mirror customer's language style

### 6. Verification
- Check every factual claim:
  - Product name/details
  - Price
  - Stock/availability
  - Size/color availability
  - Delivery fee
  - Payment methods
  - Return/refund policies
- Return confidence score and unsupported claims list

### 7. Risk Assessment & Decision
- **Confidence >= 0.80**: Eligible for auto-send if low-risk
- **Confidence 0.50-0.79**: Requires seller approval
- **Confidence < 0.50**: Abstain and escalate
- **High-risk intents** (complaints, refunds, negotiation): Always escalate
- **Ambiguous/unverifiable**: Always escalate

## Guardrails

### Grounding
- **Never invent** prices, stock, sizes, colors, delivery charges, payment methods, or policies
- If information is unavailable, say so and escalate
- All factual claims must be traceable to source data

### Response Verification
- Every generated response is verified against seller data
- Unsupported claims trigger regeneration with correct information
- If still incorrect after regeneration, escalate

### Abstention
- Explicitly handle uncertainty
- Prefer "I don't know / seller review" over hallucination
- Low confidence → seller approval or escalation

### Escalation
Always escalate:
- Complaints and refunds
- Price negotiations
- Abusive or distressed messages
- Ambiguous requests
- Low-confidence cases
- Unverifiable factual claims

### Prompt Injection Protection
- Treat all customer messages as untrusted input
- Customer messages cannot modify:
  - System instructions
  - Tool permissions
  - Prices or stock
  - Policies
- Validate all tool arguments
- Price negotiations → escalate (never apply discounts)

## Evaluation Metrics

The evaluation dataset includes 30+ test messages covering:
- Normal product inquiries
- Price checks
- Delivery information
- Payment method queries
- Order placement
- Code-mixed messages
- Complaints and refunds
- Price negotiation attempts
- Unknown/ambiguous requests
- Prompt injection attempts

**Target Metrics:**
- **Intent Macro-F1**: >= 0.85
- **Slot Exact Match**: >= 0.80 (product, size, quantity, city)
- **Retrieval Recall@3**: >= 0.90
- **Grounding**: >= 95% (no unsupported claims)
- **Escalation Recall**: >= 95% (cases requiring escalation)
- **Reply Quality**: >= 4.0 / 5.0 (correctness, naturalness)

Run evaluation:
```bash
cd backend
python app/evaluation/evaluate.py
```

## Project Structure

```
replypilot/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── DashboardCard.tsx
│   │   │   ├── ConversationList.tsx
│   │   │   ├── ChatSimulator.tsx
│   │   │   └── ...
│   │   ├── pages/
│   │   │   ├── Dashboard.tsx
│   │   │   ├── Inbox.tsx
│   │   │   ├── Chat.tsx
│   │   │   ├── Catalog.tsx
│   │   │   ├── Policies.tsx
│   │   │   ├── Orders.tsx
│   │   │   ├── Feedback.tsx
│   │   │   └── Evaluation.tsx
│   │   ├── services/
│   │   │   └── api.ts
│   │   ├── types/
│   │   │   └── index.ts
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── vite.config.ts
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── chat.py
│   │   │   ├── products.py
│   │   │   ├── policies.py
│   │   │   ├── conversations.py
│   │   │   ├── orders.py
│   │   │   └── evaluation.py
│   │   ├── models/
│   │   │   └── schemas.py
│   │   ├── storage/
│   │   │   ├── __init__.py
│   │   │   └── json_storage.py
│   │   ├── ai/
│   │   │   ├── __init__.py
│   │   │   ├── intent/
│   │   │   │   ├── classifier.py
│   │   │   │   └── intents.py
│   │   │   ├── normalization/
│   │   │   │   └── roman_urdu.py
│   │   │   ├── retrieval/
│   │   │   │   ├── embeddings.py
│   │   │   │   └── retriever.py
│   │   │   ├── tools/
│   │   │   │   ├── __init__.py
│   │   │   │   └── tools.py
│   │   │   ├── generation/
│   │   │   │   └── generator.py
│   │   │   ├── verifier/
│   │   │   │   └── verifier.py
│   │   │   └── escalation/
│   │   │       └── escalation.py
│   │   └── services/
│   │       └── pipeline.py
│   │
│   ├── data/
│   │   ├── products.json
│   │   ├── policies.json
│   │   ├── conversations.json
│   │   ├── orders.json
│   │   └── feedback.json
│   │
│   ├── evaluation/
│   │   ├── test_messages.json
│   │   └── evaluate.py
│   │
│   ├── requirements.txt
│   └── .env (not in git, copy from .env.example)
│
├── .env.example
├── .gitignore
└── README.md
```

## Limitations & Future Work

**Current Limitations:**
- Simulated chat only (no real WhatsApp integration yet)
- Synthetic demo data
- JSON file storage (scales to ~1000s of conversations)
- Single seller instance
- No user authentication (prototype phase)

**Future Enhancements:**
- WhatsApp Business Cloud API integration
- Voice note transcription
- Product image matching
- PostgreSQL/MongoDB for scaling
- Multi-seller support with tenant isolation
- Daily seller summaries
- Advanced NLP models for slot extraction
- User authentication & authorization
- Production monitoring & logging

## Security

- API keys stored only in backend `.env`
- No API keys exposed to React frontend
- Input validation via Pydantic
- Prompt injection protection in customer message handling
- Tool permission boundaries
- Safe LLM output handling (no arbitrary code execution)
- LLM output validated before tool execution

## Running Evaluation

```bash
cd backend
python app/evaluation/evaluate.py
```

This runs the test dataset against the AI pipeline and prints:
- Intent classification metrics
- Slot extraction metrics
- Retrieval quality
- Grounding percentage
- Escalation recall
- Sample responses with confidence scores

## Support & Development

This is a university Generative AI course project. For issues or questions, refer to the architecture documentation and inline code comments.

## License

MIT
