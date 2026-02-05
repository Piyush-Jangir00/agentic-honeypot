# Agentic Honey-Pot API - Implementation Summary

## ✅ All Requirements Implemented

### 1. **Accepts Incoming Message Events**
- Endpoint: `POST /api/honeypot`
- Supports first message and multi-turn conversations
- Includes `sessionId` for GUVI evaluation tracking
- Accepts metadata (channel, language, locale)

### 2. **Detects Scam Intent**
- Keyword-based detection algorithm
- Detects: "account blocked", "verify immediately", "UPI", "urgent", "suspended", "fraud", "scam"
- Returns `scamDetected: true/false`

### 3. **Hands Control to AI Agent**
- When `scamDetected = true`, automatically activates AI agent
- Agent generates human-like responses using OpenAI GPT-3.5-turbo
- Fallback responses if API key not configured

### 4. **Engages Scammers Autonomously**
- Supports multi-turn conversations with full history
- Agent responds as a "concerned but cautious user"
- Asks probing questions to extract intelligence
- Never reveals detection

### 5. **Extracts Actionable Intelligence**
Extracts the following from conversation:
- **Bank Accounts**: Regex pattern `XXXX-XXXX-XXXX`
- **UPI IDs**: Pattern `username@bank`
- **Phishing Links**: HTTP/HTTPS URLs
- **Phone Numbers**: `+91XXXXXXXXXX` format
- **Suspicious Keywords**: Lists detected scam tactics

### 6. **Returns Structured JSON Response**
```json
{
  "status": "success",
  "scamDetected": true,
  "engagementMetrics": {
    "engagementDurationSeconds": 120,
    "totalMessagesExchanged": 1
  },
  "extractedIntelligence": {
    "bankAccounts": [],
    "upiIds": [],
    "phishingLinks": [],
    "phoneNumbers": [],
    "suspiciousKeywords": []
  },
  "agentNotes": "Scam indicators detected...",
  "agentResponse": {
    "sender": "user",
    "text": "Generated response...",
    "timestamp": "ISO-8601"
  }
}
```

### 7. **Secures Access Using API Key**
- Header: `x-api-key`
- Default: `sk_test_123456789`
- Configurable via `API_KEY` environment variable
- Returns 401 if invalid

### 8. **GUVI Callback Integration** ⭐ (MANDATORY)
- Endpoint: `https://hackathon.guvi.in/api/updateHoneyPotFinalResult`
- Automatically sends final results when:
  - `scamDetected = true`
  - `totalMessagesExchanged >= 5` (sufficient engagement)
- Includes all extracted intelligence and metadata
- Async execution to avoid blocking main API response

---

## 📊 Implementation Details

### Scam Detection
```python
def detect_scam(text: str) -> bool:
    scam_keywords = [
        "account blocked", "verify immediately",
        "upi", "bank", "urgent", "suspended", "fraud", "scam"
    ]
    return any(k in text.lower() for k in scam_keywords)
```

### Intelligence Extraction
- **`extract_bank_accounts()`**: Finds `XXXX-XXXX-XXXX` patterns
- **`extract_upi_ids()`**: Finds `name@bank` patterns
- **`extract_phishing_links()`**: Finds HTTP/HTTPS URLs
- **`extract_phone_numbers()`**: Finds `+91XXXXXXXXXX` patterns
- **`extract_suspicious_keywords()`**: Identifies scam tactics

### AI Agent
```python
def generate_agent_response(conversation_history, latest_message) -> str:
    # Uses GPT-3.5-turbo to generate natural responses
    # Asks probing questions to extract intelligence
    # Falls back to canned responses if API key missing
```

### GUVI Callback
```python
def send_final_result_to_guvi(sessionId, scamDetected, totalMessages, intelligence, agentNotes):
    payload = {
        "sessionId": sessionId,
        "scamDetected": scamDetected,
        "totalMessagesExchanged": totalMessages,
        "extractedIntelligence": intelligence,
        "agentNotes": agentNotes
    }
    requests.post("https://hackathon.guvi.in/api/updateHoneyPotFinalResult", json=payload)
```

---

## 🚀 How to Run

### Local Development
```bash
python main.py
```
Server runs on `http://localhost:8000`

### Interactive API Docs
Navigate to `http://localhost:8000/docs` in your browser

### Run Tests
```bash
python test_api.py
```

---

## 📦 Deployment on Render

1. Push code to GitHub
2. Go to [Render](https://render.com)
3. Create new Web Service
4. Configure:
   - Build: `pip install -r requirements.txt`
   - Start: `python main.py`
5. Add Environment Variables:
   - `OPENAI_API_KEY`: Your OpenAI API key
   - `API_KEY`: Your secret API key

---

## 🔒 Security & Ethics

✅ No impersonation of real individuals
✅ No illegal instructions
✅ No harassment
✅ Responsible data handling
✅ API key authentication
✅ Structured data protection

---

## 📋 Example Request

```json
{
  "sessionId": "abc123-session-id",
  "message": {
    "sender": "scammer",
    "text": "Your bank account will be blocked today. Verify immediately.",
    "timestamp": "2026-01-21T10:15:30Z"
  },
  "conversationHistory": [],
  "metadata": {
    "channel": "SMS",
    "language": "English",
    "locale": "IN"
  }
}
```

---

## 🎯 Evaluation Flow (from problem statement)

1. ✅ Platform sends suspected scam message
2. ✅ System analyzes message (detect_scam)
3. ✅ If scam detected, AI Agent is activated
4. ✅ Agent continues conversation (generate_agent_response)
5. ✅ Intelligence is extracted (extract_intelligence)
6. ✅ Results returned via API response
7. ✅ **Final callback sent to GUVI endpoint** (send_final_result_to_guvi)

---

## 📝 Files

- `main.py`: Complete FastAPI implementation
- `requirements.txt`: Python dependencies
- `test_api.py`: Comprehensive test suite
- `README.md`: Setup and deployment guide

---

**Status**: ✅ **READY FOR DEPLOYMENT & EVALUATION**
