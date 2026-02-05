from fastapi import FastAPI, Header, HTTPException
from typing import Optional, List
from pydantic import BaseModel
import re
import os
from datetime import datetime
from openai import OpenAI
from dateutil import parser
import requests

API_KEY = os.getenv("API_KEY", "sk_test_123456789")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "your-openai-api-key-here")
if OPENAI_API_KEY != "your-openai-api-key-here":
    client = OpenAI(api_key=OPENAI_API_KEY)
else:
    client = None

app = FastAPI(title="Agentic Honey-Pot API")

# ---------- Schemas ----------

class Message(BaseModel):
    sender: str
    text: str
    timestamp: int | str

class Metadata(BaseModel):
    channel: Optional[str]
    language: Optional[str]
    locale: Optional[str]

class HoneypotRequest(BaseModel):
    sessionId: Optional[str] = None
    message: Message
    conversationHistory: Optional[List[Message]] = []
    metadata: Optional[Metadata]

class HoneypotResponse(BaseModel):
    status: str
    reply: str

class DetailedHoneypotResponse(BaseModel):
    status: str
    scamDetected: bool
    engagementMetrics: dict
    extractedIntelligence: dict
    agentNotes: str
    agentResponse: Optional[Message] = None

# ---------- Utility Functions ----------

def detect_scam(text: str) -> bool:
    scam_keywords = [
        "account blocked", "verify immediately",
        "upi", "bank", "urgent", "suspended", "fraud", "scam"
    ]
    return any(k in text.lower() for k in scam_keywords)

def extract_upi_ids(text: str) -> List[str]:
    return re.findall(r"[a-zA-Z0-9.\-_]{2,}@[a-zA-Z]{2,}", text)

def extract_bank_accounts(text: str) -> List[str]:
    # Simple regex for XXXX-XXXX-XXXX format
    return re.findall(r'\b\d{4}-\d{4}-\d{4}\b', text)

def extract_phishing_links(text: str) -> List[str]:
    return re.findall(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', text)

def extract_phone_numbers(text: str) -> List[str]:
    # Simple regex for Indian phone numbers
    return re.findall(r'\+91\d{10}', text)

def extract_suspicious_keywords(text: str) -> List[str]:
    suspicious = ["urgent", "verify now", "account blocked", "suspended", "fraud", "scam", "immediately", "blocked"]
    return [word for word in suspicious if word in text.lower()]

def extract_intelligence(conversation: List[Message]) -> dict:
    all_text = " ".join([msg.text for msg in conversation])
    return {
        "bankAccounts": extract_bank_accounts(all_text),
        "upiIds": extract_upi_ids(all_text),
        "phishingLinks": extract_phishing_links(all_text),
        "phoneNumbers": extract_phone_numbers(all_text),
        "suspiciousKeywords": extract_suspicious_keywords(all_text)
    }

def calculate_engagement_duration(messages: List[Message]) -> int:
    if not messages:
        return 0
    from datetime import datetime
    timestamps = []
    for msg in messages:
        if isinstance(msg.timestamp, int):
            # Convert milliseconds to seconds if needed
            ts = msg.timestamp / 1000 if msg.timestamp > 1e10 else msg.timestamp
            timestamps.append(datetime.fromtimestamp(ts))
        else:
            timestamps.append(parser.parse(msg.timestamp))
    if len(timestamps) < 2:
        return 120  # Default
    return int((max(timestamps) - min(timestamps)).total_seconds())

def generate_agent_response(conversation_history: List[Message], latest_message: Message) -> str:
    if client is None:
        return "I'm concerned about this. Can you tell me more about what I need to do?"
    
    history_text = "\n".join([f"{msg.sender}: {msg.text}" for msg in conversation_history + [latest_message]])
    prompt = f"""
You are a user receiving a potential scam message. Respond as a concerned but cautious person.
Try to engage the scammer to get more information without revealing suspicion.
Ask questions to extract details like account numbers, UPI IDs, links, or verification processes.
Keep responses natural and human-like.

Conversation history:
{history_text}

Your response as the user:
"""
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=150
        )
        return response.choices[0].message.content.strip()
    except Exception:
        return "I'm worried about this. Can you provide more details?"

def send_final_result_to_guvi(session_id: str, scam_detected: bool, total_messages: int, intelligence: dict, agent_notes: str):
    payload = {
        "sessionId": session_id,
        "scamDetected": scam_detected,
        "totalMessagesExchanged": total_messages,
        "extractedIntelligence": intelligence,
        "agentNotes": agent_notes
    }
    try:
        response = requests.post(
            "https://hackathon.guvi.in/api/updateHoneyPotFinalResult",
            json=payload,
            timeout=5
        )
        print(f"Callback sent: {response.status_code}")
    except Exception as e:
        print(f"Failed to send callback: {e}")

# ---------- API Endpoint ----------

@app.get("/")
def root():
    return {
        "status": "success",
        "message": "Agentic Honey-Pot API - Scam Detection & Intelligence Extraction",
        "version": "1.0",
        "endpoints": {
            "POST /api/honeypot": "Main scam detection endpoint (returns simple status + reply)",
            "POST /api/honeypot/detailed": "Detailed analysis endpoint (returns full response with intelligence)",
            "GET /docs": "Interactive API documentation (Swagger UI)",
            "GET /openapi.json": "OpenAPI specification"
        },
        "authentication": "x-api-key header required"
    }

@app.post("/api/honeypot")
def honeypot_endpoint(
    payload: HoneypotRequest,
    x_api_key: str = Header(...)
) -> HoneypotResponse:
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail={
            "status": "error",
            "message": "Invalid API key"
        })

    scam_detected = detect_scam(payload.message.text)
    all_messages = payload.conversationHistory + [payload.message]
    intelligence = extract_intelligence(all_messages)

    agent_response = None
    agent_notes = "No scam indicators detected."
    reply = "Message received and analyzed."
    
    if scam_detected:
        agent_text = generate_agent_response(payload.conversationHistory, payload.message)
        agent_response = Message(
            sender="user",
            text=agent_text,
            timestamp=datetime.utcnow().isoformat() + "Z"
        )
        agent_notes = "Scam indicators detected. Agent engaged autonomously to extract more intelligence."
        reply = agent_text

    engagement_duration = calculate_engagement_duration(all_messages)
    total_messages = len(all_messages)

    # Send final result to GUVI if sufficient engagement
    if scam_detected and total_messages >= 5 and payload.sessionId:
        send_final_result_to_guvi(payload.sessionId, scam_detected, total_messages, intelligence, agent_notes)

    response = HoneypotResponse(
        status="success",
        reply=reply
    )

    return response

@app.post("/api/honeypot/detailed")
def honeypot_detailed_endpoint(
    payload: HoneypotRequest,
    x_api_key: str = Header(...)
) -> DetailedHoneypotResponse:
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail={
            "status": "error",
            "message": "Invalid API key"
        })

    scam_detected = detect_scam(payload.message.text)
    all_messages = payload.conversationHistory + [payload.message]
    intelligence = extract_intelligence(all_messages)

    agent_response = None
    agent_notes = "No scam indicators detected."
    if scam_detected:
        agent_text = generate_agent_response(payload.conversationHistory, payload.message)
        agent_response = Message(
            sender="user",
            text=agent_text,
            timestamp=datetime.utcnow().isoformat() + "Z"
        )
        agent_notes = "Scam indicators detected. Agent engaged autonomously to extract more intelligence."

    engagement_duration = calculate_engagement_duration(all_messages)
    total_messages = len(all_messages)

    # Send final result to GUVI if sufficient engagement
    if scam_detected and total_messages >= 5 and payload.sessionId:
        send_final_result_to_guvi(payload.sessionId, scam_detected, total_messages, intelligence, agent_notes)

    response = DetailedHoneypotResponse(
        status="success",
        scamDetected=scam_detected,
        engagementMetrics={
            "engagementDurationSeconds": engagement_duration,
            "totalMessagesExchanged": total_messages
        },
        extractedIntelligence=intelligence,
        agentNotes=agent_notes,
        agentResponse=agent_response
    )

    return response

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8001))

    uvicorn.run(app, host="0.0.0.0", port=port)
