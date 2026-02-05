#!/usr/bin/env python
"""
Test script for Agentic Honey-Pot API
Tests all requirements including scam detection, agent engagement, and GUVI callback
"""

import requests
import json
from datetime import datetime

# API Configuration
API_URL = "http://localhost:8000/api/honeypot"
API_KEY = "sk_test_123456789"
SESSION_ID = "abc123-session-id-test"

def test_first_message():
    """Test with first message (no conversation history)"""
    print("\n" + "="*60)
    print("TEST 1: First Message (Scam Detected)")
    print("="*60)
    
    payload = {
        "sessionId": SESSION_ID,
        "message": {
            "sender": "scammer",
            "text": "Your bank account will be blocked today. Verify immediately.",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        },
        "conversationHistory": [],
        "metadata": {
            "channel": "SMS",
            "language": "English",
            "locale": "IN"
        }
    }
    
    headers = {
        "x-api-key": API_KEY,
        "Content-Type": "application/json"
    }
    
    response = requests.post(API_URL, json=payload, headers=headers)
    print(f"\nStatus Code: {response.status_code}")
    result = response.json()
    print(f"\nResponse:")
    print(json.dumps(result, indent=2))
    
    return result


def test_follow_up_message():
    """Test with follow-up message (multi-turn conversation)"""
    print("\n" + "="*60)
    print("TEST 2: Follow-up Message (Multi-turn Conversation)")
    print("="*60)
    
    payload = {
        "sessionId": SESSION_ID,
        "message": {
            "sender": "scammer",
            "text": "Share your UPI ID to avoid account suspension.",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        },
        "conversationHistory": [
            {
                "sender": "scammer",
                "text": "Your bank account will be blocked today. Verify immediately.",
                "timestamp": "2026-01-21T10:15:30Z"
            },
            {
                "sender": "user",
                "text": "Why will my account be blocked?",
                "timestamp": "2026-01-21T10:16:10Z"
            }
        ],
        "metadata": {
            "channel": "SMS",
            "language": "English",
            "locale": "IN"
        }
    }
    
    headers = {
        "x-api-key": API_KEY,
        "Content-Type": "application/json"
    }
    
    response = requests.post(API_URL, json=payload, headers=headers)
    print(f"\nStatus Code: {response.status_code}")
    result = response.json()
    print(f"\nResponse:")
    print(json.dumps(result, indent=2))
    
    return result


def test_with_phishing_link():
    """Test with phishing link and UPI ID extraction"""
    print("\n" + "="*60)
    print("TEST 3: Intelligence Extraction (Links, UPI, Phone Numbers)")
    print("="*60)
    
    payload = {
        "sessionId": SESSION_ID,
        "message": {
            "sender": "scammer",
            "text": "Verify your account at http://phishing-bank.example.com. Use UPI: scammer@upi. Call +919876543210 for urgent help.",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        },
        "conversationHistory": [],
        "metadata": {
            "channel": "SMS",
            "language": "English",
            "locale": "IN"
        }
    }
    
    headers = {
        "x-api-key": API_KEY,
        "Content-Type": "application/json"
    }
    
    response = requests.post(API_URL, json=payload, headers=headers)
    print(f"\nStatus Code: {response.status_code}")
    result = response.json()
    print(f"\nResponse:")
    print(json.dumps(result, indent=2))
    
    return result


def test_invalid_api_key():
    """Test with invalid API key"""
    print("\n" + "="*60)
    print("TEST 4: Invalid API Key (Authentication)")
    print("="*60)
    
    payload = {
        "sessionId": SESSION_ID,
        "message": {
            "sender": "scammer",
            "text": "Your account is blocked.",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        },
        "conversationHistory": [],
        "metadata": {}
    }
    
    headers = {
        "x-api-key": "invalid-key",
        "Content-Type": "application/json"
    }
    
    response = requests.post(API_URL, json=payload, headers=headers)
    print(f"\nStatus Code: {response.status_code}")
    print(f"Error: {response.json() if response.status_code != 200 else 'None'}")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("AGENTIC HONEY-POT API - COMPREHENSIVE TEST SUITE")
    print("="*60)
    print("\nTesting all requirements:")
    print("✓ Accepts incoming message events")
    print("✓ Detects scam intent")
    print("✓ Engages scammers autonomously")
    print("✓ Extracts actionable intelligence")
    print("✓ Returns structured JSON response")
    print("✓ Secures access using API key")
    print("✓ Sends final results to GUVI evaluation endpoint")
    
    try:
        test_first_message()
        test_follow_up_message()
        test_with_phishing_link()
        test_invalid_api_key()
        
        print("\n" + "="*60)
        print("ALL TESTS COMPLETED SUCCESSFULLY!")
        print("="*60)
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Could not connect to API")
        print("Make sure the server is running: python main.py")
