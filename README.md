# Agentic Honey-Pot API

This is a REST API for detecting scam messages and autonomously engaging scammers to extract intelligence.

## Local Setup

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Set environment variables:
   - `OPENAI_API_KEY`: Your OpenAI API key for AI-powered agent responses.
   - `API_KEY`: Your API key for authentication (default: sk_test_123456789)

3. Run the server:
   ```
   python main.py
   ```
   Server will bind to `0.0.0.0:8000` (all interfaces)

4. Access the API:
   - **Docs**: `http://localhost:8000/docs`
   - **API**: `http://localhost:8000/api/honeypot`
   - **ReDoc**: `http://localhost:8000/redoc`

⚠️ **Important**: Use `localhost` or `127.0.0.1`, NOT `0.0.0.0` in your browser

## Deployment on Render

1. Push this code to a GitHub repository.

2. Go to [Render](https://render.com) and sign up/login.

3. Click "New" > "Web Service".

4. Connect your GitHub repo.

5. Configure:
   - **Name**: agentic-honeypot
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python main.py`

6. Add Environment Variables:
   - `OPENAI_API_KEY`: Your OpenAI API key
   - `API_KEY`: Your secret API key

7. Click "Create Web Service".

Render will provide a public URL like `https://your-app.onrender.com`.

## API Endpoint

- **POST** `/api/honeypot`
- **Full URL**: `http://localhost:8000/api/honeypot`

Headers:
- `x-api-key`: Your API key (default: `sk_test_123456789`)
- `Content-Type`: `application/json`

Request Body: See problem statement for format, including sessionId.

Response: JSON with scam detection, intelligence, and agent response.

Automatically sends final results to GUVI evaluation endpoint (5+ messages).

## Testing the API

### Interactive Docs (Recommended)
Open `http://localhost:8000/docs` in your browser - Full Swagger UI with "Try it out" button

### Using curl
```bash
curl -X POST "http://localhost:8000/api/honeypot" \
  -H "x-api-key: sk_test_123456789" \
  -H "Content-Type: application/json" \
  -d '{"sessionId":"abc123","message":{"sender":"scammer","text":"Your bank account will be blocked today. Verify immediately.","timestamp":"2026-01-21T10:15:30Z"},"conversationHistory":[],"metadata":{"channel":"SMS","language":"English","locale":"IN"}}'
```