# ReplyPilot Development Roadmap

## Phase Overview

```
Phase 1: ✅ COMPLETE
  Structure, backend, frontend, demo data

Phase 2-3: 🔲 DATA MANAGEMENT
  Product/policy/conversation management, persistence

Phase 4-8: 🔲 AI PIPELINE CORE
  Intent → Retrieval → Tools → Generation → Verification

Phase 9-10: 🔲 SAFETY & SELLER INTERFACE
  Confidence, escalation, approval workflow

Phase 11-13: 🔲 POLISH & DEPLOYMENT
  Evaluation, security, UI refinement
```

---

## Phase 2: Product & Policy Management

**Goal**: Make product and policy management fully functional

**Tasks**:
- [ ] Implement product CRUD in frontend (create, edit, delete forms)
- [ ] Test product persistence across server restarts
- [ ] Implement policy editing form
- [ ] Add validation for product data
- [ ] Add validation for policy data
- [ ] Display stock levels with visual indicators
- [ ] Add bulk import from CSV (optional)

**Acceptance Criteria**:
- Create new product → stored in JSON → retrievable after restart
- Edit product price/stock → saved and reflected in catalog
- Edit policy → saved and used in delivery calculations
- Form validation prevents invalid data

**Estimated Time**: 4-6 hours / person

---

## Phase 3: Conversations & Order Storage

**Goal**: Persist and retrieve conversations and orders

**Tasks**:
- [ ] Store each chat message in conversation
- [ ] Retrieve conversation history
- [ ] Display conversation list in Inbox page
- [ ] Show individual conversation with all messages
- [ ] Implement order creation from chat
- [ ] Store order and show in Orders page
- [ ] Update order status workflow

**Acceptance Criteria**:
- Send message → stored in conversations.json
- Restart server → old conversations still there
- Order created → shows in Orders page
- Order status updates persist

**Estimated Time**: 4-5 hours / person

---

## Phase 4: Intent & Slot Classification

**Goal**: Understand customer messages (intent + entities)

**Tasks**:
- [ ] Implement `LLMIntentClassifier` using LLM API
  - Design system prompt for intent detection
  - Design JSON output schema
- [ ] Implement `BaselineIntentClassifier` (keyword fallback)
- [ ] Extract slots (product, size, quantity, city, color)
- [ ] Test on 25 test messages
- [ ] Measure: Macro-F1 >= 0.85, Slot EM >= 0.80
- [ ] Add error handling for LLM failures

**Key Methods**:
```python
LLMIntentClassifier.classify(message: str) -> (IntentEnum, float)
```

**Acceptance Criteria**:
- Classification F1 >= 0.85 on test set
- Slot extraction accuracy >= 0.80
- Handles all 9 intent types
- Fallback to baseline classifier if LLM fails

**Estimated Time**: 6-8 hours / person

---

## Phase 5: Roman Urdu Normalization & RAG

**Goal**: Normalize text and implement semantic retrieval

**Tasks**:
- [ ] Expand normalization rules (20+ variations)
- [ ] Test normalization on test messages
- [ ] Implement embedding generation (OpenAI embeddings)
- [ ] Build product embedding index
- [ ] Implement hybrid retrieval (BM25 + dense)
  - Keyword matching for product search
  - Dense embedding retrieval for semantic matching
  - Combine results with weighted scoring
- [ ] Test: Recall@3 >= 0.90
- [ ] Add policy retrieval

**Key Methods**:
```python
Retriever.retrieve_products(query, top_k=3) -> List[Product]
Retriever.hybrid_retrieve(query, top_k=3) -> List[Any]
```

**Acceptance Criteria**:
- Normalization handles 95%+ of common variations
- Retrieval Recall@3 >= 0.90 on test set
- Fast retrieval (< 100ms per query)
- Handles both product and policy retrieval

**Estimated Time**: 8-10 hours / person

---

## Phase 6: Tool Execution

**Goal**: Execute backend tools for authoritative data

**Tasks**:
- [ ] Implement `StockCheckTool` - verify availability
- [ ] Implement `PriceLookupTool` - get current price
- [ ] Implement `DeliveryFeeTool` - calculate shipping
- [ ] Implement `CreateOrderTool` - create orders
- [ ] Implement `EscalateTool` - mark for escalation
- [ ] Add tool validation (check arguments)
- [ ] Add error handling (product not found, etc.)
- [ ] Integrate tools into pipeline

**Tool Signatures**:
```python
await StockCheckTool.execute(product_id, size)
await PriceLookupTool.execute(product_id)
await DeliveryFeeTool.execute(city)
await CreateOrderTool.execute(product_id, size, quantity, city)
```

**Acceptance Criteria**:
- All tools execute correctly
- Tool results match source data
- Proper error messages for missing data
- Tools integrated into chat pipeline

**Estimated Time**: 5-6 hours / person

---

## Phase 7: Response Generation

**Goal**: Generate natural, language-matched responses

**Tasks**:
- [ ] Implement `ResponseGenerator` using LLM
  - System prompt for response generation
  - Few-shot examples from feedback
  - Preserve customer language style
- [ ] Detect language style (roman_urdu, english, mixed)
- [ ] Mirror language in response
- [ ] Generate responses based on intent & context
- [ ] Add greeting/closing patterns
- [ ] Test on 25 test messages
- [ ] Measure: Reply Quality >= 4.0/5

**Key Methods**:
```python
await ResponseGenerator.generate(
    message, intent, retrieved_info, 
    tool_results, language_style
) -> str

await ResponseGenerator.mirror_language_style(
    text, style
) -> str
```

**Acceptance Criteria**:
- Responses sound natural (avg 4.0+/5 rating)
- Language style matches customer (Roman Urdu/English)
- Responses are grounded (not making things up)
- Responses are concise and relevant

**Estimated Time**: 6-8 hours / person

---

## Phase 8: Response Verification

**Goal**: Verify responses against source data

**Tasks**:
- [ ] Implement `ResponseVerifier`
  - Check product names/existence
  - Verify prices match source
  - Verify stock availability
  - Verify delivery info
  - Verify payment methods
  - Verify policies mentioned
- [ ] Extract factual claims from response
- [ ] Cross-reference with source data
- [ ] Generate confidence score
- [ ] List unsupported claims
- [ ] Regenerate if claims are unsupported
- [ ] Test: Grounding >= 95%

**Key Methods**:
```python
await ResponseVerifier.verify(
    response_text, tool_results
) -> VerificationResult {
    supported: bool,
    confidence: float,
    unsupported_claims: List[str],
    verified_facts: List[str]
}
```

**Acceptance Criteria**:
- Detects fabricated prices/stock
- Detects unsupported claims (95%+ accuracy)
- Confidence score correlates with correctness
- Regeneration works for unsupported claims

**Estimated Time**: 7-9 hours / person

---

## Phase 9: Confidence & Risk Assessment

**Goal**: Smart escalation based on confidence and risk

**Tasks**:
- [ ] Implement confidence thresholds
  - >= 0.80: eligible for auto-send (if low-risk)
  - 0.50-0.79: requires seller approval
  - < 0.50: escalate
- [ ] Implement risk classification
  - High-risk intents: complaint, refund, negotiation
  - High-risk content: abusive, distressed
  - Ambiguous requests
- [ ] Implement abstention logic
  - Prefer "I don't know" over hallucination
- [ ] Use `EscalationHandler`
- [ ] Update chat pipeline decision logic

**Key Methods**:
```python
should_escalate, reason = EscalationHandler.should_escalate(
    intent, confidence
)
```

**Acceptance Criteria**:
- Auto-send: confidence >= 0.80 AND low-risk
- Approval required: 0.50-0.79
- Escalate: low confidence OR high-risk
- Escalation Recall >= 95%

**Estimated Time**: 4-5 hours / person

---

## Phase 10: Seller Approval & Feedback

**Goal**: Seller can approve, edit, or escalate responses

**Tasks**:
- [ ] Implement approval workflow in frontend
- [ ] Implement edit interface
  - Show AI draft
  - Allow seller to modify
  - Save seller response
- [ ] Store feedback entry with metadata
  - customer_message
  - ai_draft
  - seller_response
  - intent
  - timestamp
- [ ] Use feedback as few-shot examples for future generation
- [ ] Display Inbox with pending approvals
- [ ] Add Feedback page to view past edits

**Acceptance Criteria**:
- Seller can approve → response sent
- Seller can edit → saves feedback + sends
- Seller can escalate → marks as escalated
- Feedback stored and retrievable
- Feedback improves future responses (qualitative)

**Estimated Time**: 5-6 hours / person

---

## Phase 11: Evaluation Dashboard

**Goal**: Calculate and display evaluation metrics

**Tasks**:
- [ ] Run evaluation on 25 test messages
- [ ] Calculate Intent Macro-F1
- [ ] Calculate Slot Exact Match
- [ ] Calculate Retrieval Recall@3
- [ ] Calculate Grounding %
- [ ] Calculate Escalation Recall
- [ ] Calculate Reply Quality average
- [ ] Display metrics in Evaluation page
- [ ] Color-code: green (target met), yellow (90%), red (below 90%)
- [ ] Add detailed metric explanations

**Acceptance Criteria**:
- All 6 metrics calculated
- Display updated on page refresh
- Color indicators working
- Metrics meet/exceed targets

**Estimated Time**: 4-5 hours / person

---

## Phase 12: Security & Error Handling

**Goal**: Production-ready error handling and security

**Tasks**:
- [ ] Add prompt injection protection
  - Detect injection attempts
  - Log suspicious patterns
  - Sanitize inputs
- [ ] Add input validation everywhere
  - Product IDs
  - City names
  - Quantities
  - API calls
- [ ] Add error logging
  - Failed API calls
  - Invalid data
  - System errors
- [ ] Add retry logic for LLM API
- [ ] Add rate limiting (optional)
- [ ] Add CORS security headers
- [ ] Test edge cases
  - Empty/missing data
  - Very long inputs
  - Special characters
  - API timeouts

**Acceptance Criteria**:
- Prompt injection attempts are blocked
- All inputs validated
- Graceful error messages to user
- System handles API failures
- No sensitive data in logs

**Estimated Time**: 5-7 hours / person

---

## Phase 13: Polish & Demo Readiness

**Goal**: Final UI/UX polish and demo preparation

**Tasks**:
- [ ] Polish UI/UX
  - Responsive design
  - Loading states
  - Error messages
  - Success confirmations
- [ ] Add animations/transitions
- [ ] Improve accessibility (WCAG)
- [ ] Write clear example messages
- [ ] Create demo script
  - 5 key scenarios
  - Expected outputs
  - Timing
- [ ] Test on mobile
- [ ] Optimize performance
  - Backend response times
  - Frontend load times
- [ ] Create helpful tooltips

**Acceptance Criteria**:
- Smooth, professional UI
- Mobile responsive
- 4-5 minute demo flow working
- All pages functional
- No console errors

**Estimated Time**: 6-8 hours / person

---

## Timeline Summary

| Phase | Description | Hours | Status |
|-------|-------------|-------|--------|
| 1 | Structure & Setup | 12 | ✅ |
| 2 | Product Management | 5 | 🔲 |
| 3 | Conversation/Orders | 4 | 🔲 |
| 4 | Intent Classification | 7 | 🔲 |
| 5 | RAG & Normalization | 9 | 🔲 |
| 6 | Tools | 5 | 🔲 |
| 7 | Generation | 7 | 🔲 |
| 8 | Verification | 8 | 🔲 |
| 9 | Confidence & Risk | 4 | 🔲 |
| 10 | Approval & Feedback | 5 | 🔲 |
| 11 | Evaluation Metrics | 4 | 🔲 |
| 12 | Security & Errors | 6 | 🔲 |
| 13 | Polish & Demo | 7 | 🔲 |
| **TOTAL** | **Full MVP** | **83 hours** | 🔲 |

**Per person**: ~40-45 hours (3-4 weeks @ 8-10 hrs/week)

---

## Dependency Chain

```
Phase 1 ✅
  ↓
Phase 2 (Product)
  ↓
Phase 3 (Storage)
  ↓
Phase 4 (Intent)  Phase 5 (RAG)  Phase 6 (Tools)
  ↓               ↓               ↓
  └─────────────→ Phase 7 (Generation)
                  ↓
                Phase 8 (Verification)
                  ↓
                Phase 9 (Confidence)
                  ↓
                Phase 10 (Approval)
                  ↓
                Phase 11 (Evaluation)
                  ↓
                Phase 12 (Security)
                  ↓
                Phase 13 (Polish)
```

---

## Tips for Implementation

**Start with**:
1. Phase 2 (quick wins, builds confidence)
2. Phase 4 (core AI, biggest impact)
3. Phase 5 (most complex, start early)

**Work in parallel**:
- Frontend person: Phases 2-3, 10-13
- Backend person: Phases 4-9, 12

**Testing approach**:
- Build incrementally
- Use 25 test messages from evaluation dataset
- Test each phase with real messages
- Measure against target metrics

**Demo strategy**:
- After Phase 8: Can demo grounded generation
- After Phase 9: Can demo safe escalation
- After Phase 11: Can show full metrics
- After Phase 13: Ready for final presentation

---

**Good luck! 🚀**
