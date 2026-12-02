# WhatsApp API Testing Guide

## How to Test Your WhatsApp Integration

There are multiple ways to test your WhatsApp integration without needing to actually send WhatsApp messages.

---

## Method 1: Direct API Testing (Easiest)

### Test 1a: Health Check

**What it does**: Verifies your credentials are loaded correctly

```bash
curl http://localhost:8000/api/whatsapp/health
```

**Expected Response**:
```json
{
  "status": "healthy",
  "api_key_configured": true,
  "phone_number_id_configured": true,
  "message": "WhatsApp integration ready"
}
```

---

### Test 1b: Send a Test Message

**What it does**: Sends a message via WhatsApp API (requires a real WhatsApp phone number)

```bash
curl -X POST http://localhost:8000/api/whatsapp/send \
  -H "Content-Type: application/json" \
  -d '{
    "recipient_phone": "+923001234567",
    "message_text": "Test message from ReplyPilot!"
  }'
```

**Replace**: `+923001234567` with an actual WhatsApp number (must have country code)

**Expected Response**:
```json
{
  "success": true,
  "message_id": "wamid.xxx",
  "status": "sent"
}
```

---

## Method 2: Webhook Testing (Simulate Incoming Messages)

### Test 2a: Simulate a Customer Message

**What it does**: Sends a fake WhatsApp webhook to test message processing

```bash
curl -X POST http://localhost:8000/api/whatsapp/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "object": "whatsapp_business_account",
    "entry": [{
      "id": "123456789",
      "changes": [{
        "value": {
          "messaging_product": "whatsapp",
          "messages": [{
            "from": "923001234567",
            "id": "wamid.test123",
            "timestamp": "1234567890",
            "type": "text",
            "text": {
              "body": "bhai black shirt M available hai?"
            }
          }],
          "contacts": [{
            "profile": {
              "name": "Ahmed"
            },
            "wa_id": "923001234567"
          }]
        }
      }]
    }]
  }'
```

**What happens**:
1. Backend receives webhook
2. Parses message: "bhai black shirt M available hai?"
3. Runs through ReplyPilot pipeline
4. Processes intent: "availability"
5. Generates response: "Jee bhai, available hai!"
6. Verifies facts
7. Decides to auto-send (if confident)
8. Sends response back via WhatsApp API

**Expected Response**:
```json
{
  "status": "ok"
}
```

**What to look for in backend logs**:
```
INFO:app.api.whatsapp:Received WhatsApp webhook
INFO:app.api.whatsapp:Event type: message
INFO:app.api.whatsapp:Processing WhatsApp message from 923001234567
INFO:app.services.pipeline:Processing message: "bhai black shirt M available hai?"
INFO:app.api.whatsapp:Auto-sent response to 923001234567
```

---

### Test 2b: Simulate Different Intents

#### Test a Price Query
```bash
curl -X POST http://localhost:8000/api/whatsapp/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "object": "whatsapp_business_account",
    "entry": [{
      "changes": [{
        "value": {
          "messaging_product": "whatsapp",
          "messages": [{
            "from": "923001234567",
            "id": "wamid.test124",
            "timestamp": "1234567890",
            "type": "text",
            "text": {
              "body": "black shirt kitni hai?"
            }
          }],
          "contacts": [{
            "profile": {"name": "Hassan"}
          }]
        }
      }]
    }]
  }'
```

#### Test a Delivery Query
```bash
curl -X POST http://localhost:8000/api/whatsapp/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "object": "whatsapp_business_account",
    "entry": [{
      "changes": [{
        "value": {
          "messaging_product": "whatsapp",
          "messages": [{
            "from": "923001234567",
            "id": "wamid.test125",
            "timestamp": "1234567890",
            "type": "text",
            "text": {
              "body": "Islamabad mein delivery kitnay din mein?"
            }
          }],
          "contacts": [{
            "profile": {"name": "Fatima"}
          }]
        }
      }]
    }]
  }'
```

#### Test a Negotiation (High-Risk)
```bash
curl -X POST http://localhost:8000/api/whatsapp/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "object": "whatsapp_business_account",
    "entry": [{
      "changes": [{
        "value": {
          "messaging_product": "whatsapp",
          "messages": [{
            "from": "923001234567",
            "id": "wamid.test126",
            "timestamp": "1234567890",
            "type": "text",
            "text": {
              "body": "50% discount de do"
            }
          }],
          "contacts": [{
            "profile": {"name": "Ali"}
          }]
        }
      }]
    }]
  }'
```

**Expected**: Message should be escalated (high-risk) to seller ⚠️

#### Test a Complaint (High-Risk)
```bash
curl -X POST http://localhost:8000/api/whatsapp/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "object": "whatsapp_business_account",
    "entry": [{
      "changes": [{
        "value": {
          "messaging_product": "whatsapp",
          "messages": [{
            "from": "923001234567",
            "id": "wamid.test127",
            "timestamp": "1234567890",
            "type": "text",
            "text": {
              "body": "product damaged hai, refund chahiye"
            }
          }],
          "contacts": [{
            "profile": {"name": "Zainab"}
          }]
        }
      }]
    }]
  }'
```

**Expected**: Message should be escalated (complaint + refund) to seller ⚠️

---

## Method 3: Using Postman or Thunder Client

### Setup Postman Collection

Create requests in Postman:

1. **Request 1: Health Check**
   - Method: GET
   - URL: `http://localhost:8000/api/whatsapp/health`
   - Headers: None

2. **Request 2: Send Message**
   - Method: POST
   - URL: `http://localhost:8000/api/whatsapp/send`
   - Headers: `Content-Type: application/json`
   - Body: 
   ```json
   {
     "recipient_phone": "+923001234567",
     "message_text": "Test from Postman"
   }
   ```

3. **Request 3: Simulate Webhook**
   - Method: POST
   - URL: `http://localhost:8000/api/whatsapp/webhook`
   - Headers: `Content-Type: application/json`
   - Body: (use Test 2a webhook payload above)

---

## Method 4: Using Python Script

Create a test script: `test_whatsapp.py`

```python
import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("\n=== Health Check ===")
    response = requests.get(f"{BASE_URL}/api/whatsapp/health")
    print(json.dumps(response.json(), indent=2))
    return response.json()["status"] == "healthy"

def test_send_message(phone_number, message):
    """Test sending a message"""
    print(f"\n=== Sending Message to {phone_number} ===")
    payload = {
        "recipient_phone": phone_number,
        "message_text": message
    }
    response = requests.post(f"{BASE_URL}/api/whatsapp/send", json=payload)
    print(json.dumps(response.json(), indent=2))
    return response.json().get("success", False)

def test_webhook_message(phone_number, message_text):
    """Test webhook message processing"""
    print(f"\n=== Webhook Test: {message_text} ===")
    payload = {
        "object": "whatsapp_business_account",
        "entry": [{
            "id": "123456",
            "changes": [{
                "value": {
                    "messaging_product": "whatsapp",
                    "messages": [{
                        "from": phone_number.lstrip("+"),
                        "id": "wamid.test",
                        "timestamp": "1234567890",
                        "type": "text",
                        "text": {
                            "body": message_text
                        }
                    }],
                    "contacts": [{
                        "profile": {"name": "Test User"},
                        "wa_id": phone_number.lstrip("+")
                    }]
                }
            }]
        }]
    }
    response = requests.post(f"{BASE_URL}/api/whatsapp/webhook", json=payload)
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

# Run tests
if __name__ == "__main__":
    print("🧪 WhatsApp Integration Test Suite")
    
    # Test 1: Health
    health_ok = test_health()
    if not health_ok:
        print("❌ Health check failed!")
        exit(1)
    
    print("\n✅ Health check passed!")
    
    # Test 2: Webhook messages (various intents)
    test_cases = [
        ("923001234567", "bhai black shirt M available hai?"),
        ("923001234567", "shirt kitni hai?"),
        ("923001234567", "Islamabad mein delivery kitnay din mein?"),
        ("923001234567", "50% discount de do"),
        ("923001234567", "product damaged hai, refund chahiye"),
    ]
    
    for phone, msg in test_cases:
        test_webhook_message(phone, msg)
        print("---")
    
    print("\n✅ All tests completed!")
```

**Run it**:
```bash
python test_whatsapp.py
```

---

## Method 5: Using ngrok + Real WhatsApp (Most Realistic)

### Setup

1. **Install ngrok** (if not already):
   ```bash
   # Windows
   choco install ngrok
   
   # Or download from: https://ngrok.com/download
   ```

2. **Start ngrok**:
   ```bash
   ngrok http 8000
   ```
   
   You'll see:
   ```
   Session Status    online
   Session Expires   ...
   Version           ...
   Region            us
   Web Interface     http://127.0.0.1:4040
   Forwarding        https://abc123def456.ngrok.io -> http://localhost:8000
   ```

3. **Copy the HTTPS URL**: `https://abc123def456.ngrok.io`

4. **Configure webhook in Meta Business Manager**:
   - Go to your WhatsApp app settings
   - Webhooks section
   - Callback URL: `https://abc123def456.ngrok.io/api/whatsapp/webhook`
   - Verify Token: `replypilot_webhook_token_2024`
   - Click Verify and Save

5. **Send a real WhatsApp message**:
   - From any phone with WhatsApp
   - Send a message to your business number
   - ReplyPilot will receive it via ngrok tunnel
   - See the response instantly!

6. **Monitor in ngrok dashboard**:
   - Open: `http://127.0.0.1:4040`
   - See all requests in real-time
   - Inspect request/response payloads

---

## Expected Test Results

### For "bhai black shirt M available hai?"

**Pipeline Flow**:
```
Understanding:
  - Intent: availability
  - Language: roman_urdu
  - Slots: product=shirt, color=black, size=M

Retrieval:
  - Found: Classic Black Shirt (SKU: BS-001)
  - Price: 2499 PKR
  - Stock: 7 units

Tools:
  - Stock check: 7 available ✅
  - Price lookup: 2499 PKR ✅

Generation:
  - Response: "Jee bhai, black shirt M mein 7 pieces available hain"

Verification:
  - Fact check: Passed ✅
  - Confidence: 94%
  - Supported: Yes ✅

Decision:
  - Auto-send: Yes (confidence 94%, low-risk)
  - Response sent ✅
```

### For "50% discount de do" (Negotiation)

**Expected**:
```
Understanding:
  - Intent: negotiation
  - Risk: HIGH ⚠️

Decision:
  - Action: ESCALATE to seller
  - Reason: High-risk intent (negotiation)
  - Response: NOT auto-sent ❌
```

### For "product damaged hai, refund chahiye" (Complaint)

**Expected**:
```
Understanding:
  - Intent: complaint + refund
  - Risk: HIGH ⚠️

Decision:
  - Action: ESCALATE to seller
  - Reason: High-risk intent (complaint + refund)
  - Response: NOT auto-sent ❌
  - Queue for seller review
```

---

## Troubleshooting

### "API Key configured: false"
- **Issue**: .env not loaded
- **Fix**: Restart backend: `python -m uvicorn app.main:app --reload --port 8000`

### "Failed to send WhatsApp message"
- **Issue**: Invalid phone number or rate limit
- **Fix**: 
  - Ensure phone number has +country code
  - Check API key is valid
  - Check rate limits (WhatsApp has daily limits)

### "Webhook verification failed"
- **Issue**: Token doesn't match
- **Fix**: Ensure `WHATSAPP_WEBHOOK_VERIFY_TOKEN` matches in Meta Business Manager

### "No response after sending webhook"
- **Issue**: Backend may not be processing
- **Fix**: 
  - Check backend logs
  - Verify webhook URL is correct
  - Ensure backend is running

---

## Check Backend Logs

Watch logs while testing:

```bash
# Terminal 1: Run backend
python -m uvicorn app.main:app --reload --port 8000

# Terminal 2: Send test request
curl -X POST http://localhost:8000/api/whatsapp/webhook \
  -H "Content-Type: application/json" \
  -d '...'
```

You should see logs like:
```
INFO:app.api.whatsapp:Received WhatsApp webhook
INFO:app.api.whatsapp:Event type: message
INFO:app.services.pipeline:Processing message: ...
INFO:app.ai.intent.classifier:Intent: availability
INFO:app.ai.retrieval.retriever:Retrieved 1 products
INFO:app.ai.generation.generator:Response generated
INFO:app.ai.verifier.verifier:Verification passed (94% confidence)
INFO:app.api.whatsapp:Auto-sent response to ...
```

---

## Summary of Test Methods

| Method | Complexity | Real Testing | Speed |
|--------|-----------|--------------|-------|
| Health Check | ⭐ Easy | No | Instant |
| Direct API Send | ⭐⭐ Easy | Partial | Instant |
| Webhook Simulation | ⭐⭐ Easy | Full (simulated) | Instant |
| Postman/Thunder | ⭐⭐ Easy | Full (simulated) | Instant |
| Python Script | ⭐⭐⭐ Medium | Full (simulated) | Instant |
| ngrok + Real | ⭐⭐⭐⭐ Hard | Full (real) | Instant |

**Recommended**: Start with **Webhook Simulation** (Method 2) for quick testing, then use **ngrok** (Method 5) for real-world testing.

---

## Next Steps

1. ✅ Test health check (should show "healthy")
2. ✅ Test webhook simulation with various intents
3. ✅ Check backend logs for processing details
4. ✅ Use ngrok + real WhatsApp for end-to-end testing
5. ✅ Deploy to production when confident

You're all set to test! 🚀
