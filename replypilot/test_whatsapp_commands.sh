#!/bin/bash
# WhatsApp Integration Testing Commands

echo "🧪 WhatsApp Integration Test Suite"
echo "===================================="
echo ""

# Test 1: Health Check
echo "Test 1: Health Check"
echo "Command: curl http://localhost:8000/api/whatsapp/health"
curl http://localhost:8000/api/whatsapp/health
echo ""
echo ""

# Test 2: Simulate availability query
echo "Test 2: Simulate Message - 'bhai black shirt M available hai?'"
curl -X POST http://localhost:8000/api/whatsapp/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "object": "whatsapp_business_account",
    "entry": [{
      "id": "123456",
      "changes": [{
        "value": {
          "messaging_product": "whatsapp",
          "messages": [{
            "from": "923001234567",
            "id": "wamid.test1",
            "timestamp": "1234567890",
            "type": "text",
            "text": {
              "body": "bhai black shirt M available hai?"
            }
          }],
          "contacts": [{
            "profile": {"name": "Ahmed"},
            "wa_id": "923001234567"
          }]
        }
      }]
    }]
  }'
echo ""
echo ""

# Test 3: Simulate price query
echo "Test 3: Simulate Message - 'black shirt kitni hai?'"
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
            "id": "wamid.test2",
            "timestamp": "1234567890",
            "type": "text",
            "text": {"body": "black shirt kitni hai?"}
          }],
          "contacts": [{
            "profile": {"name": "Hassan"},
            "wa_id": "923001234567"
          }]
        }
      }]
    }]
  }'
echo ""
echo ""

# Test 4: Simulate delivery query
echo "Test 4: Simulate Message - 'Islamabad mein delivery kitnay din mein?'"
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
            "id": "wamid.test3",
            "timestamp": "1234567890",
            "type": "text",
            "text": {"body": "Islamabad mein delivery kitnay din mein?"}
          }],
          "contacts": [{
            "profile": {"name": "Fatima"},
            "wa_id": "923001234567"
          }]
        }
      }]
    }]
  }'
echo ""
echo ""

# Test 5: Simulate high-risk negotiation
echo "Test 5: HIGH-RISK - Simulate Message - '50% discount de do'"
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
            "id": "wamid.test4",
            "timestamp": "1234567890",
            "type": "text",
            "text": {"body": "50% discount de do"}
          }],
          "contacts": [{
            "profile": {"name": "Ali"},
            "wa_id": "923001234567"
          }]
        }
      }]
    }]
  }'
echo ""
echo ""

# Test 6: Simulate high-risk complaint
echo "Test 6: HIGH-RISK - Simulate Message - 'product damaged hai, refund chahiye'"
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
            "id": "wamid.test5",
            "timestamp": "1234567890",
            "type": "text",
            "text": {"body": "product damaged hai, refund chahiye"}
          }],
          "contacts": [{
            "profile": {"name": "Zainab"},
            "wa_id": "923001234567"
          }]
        }
      }]
    }]
  }'
echo ""
echo ""

echo "✅ All tests completed!"
echo "Check backend logs and frontend conversations to see results"
