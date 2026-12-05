
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from dotenv import load_dotenv
from google import genai


# Project directory
BASE_DIR = Path(__file__).resolve().parent

# Create folders automatically
(BASE_DIR / "templates").mkdir(exist_ok=True)
(BASE_DIR / "static").mkdir(exist_ok=True)

# Create a basic HTML file if missing
html_file = BASE_DIR / "templates" / "index.html"

if not html_file.exists():
    html_file.write_text("""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>My AI Chatbot</title>
</head>
<body>
    <h1>Welcome to My AI Chatbot</h1>

    <div id="chat-box"></div>

    <input type="text" id="user-input" placeholder="Ask something...">
    <button onclick="sendMessage()">Send</button>

    <script src="/static/script.js"></script>
</body>
</html>
""", encoding="utf-8")


# Load environment variables
load_dotenv(BASE_DIR / ".env")

api_key = os.getenv("GEMINI_API_KEY")

# Create Gemini client only if key exists
client = genai.Client(api_key=api_key) if api_key else None

# FastAPI application
app = FastAPI(title="My AI Chatbot")

# Static files
app.mount(
    "/static",
    StaticFiles(directory=str(BASE_DIR / "static")),
    name="static"
)


# Request model
class ChatRequest(BaseModel):
    message: str


# Home page
@app.get("/")
def home():
    return FileResponse(html_file)


# Gemini test
@app.get("/test-gemini")
def test_gemini():

    if client is None:
        raise HTTPException(500, "Gemini API key is missing")

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents="Say hello"
        )

        return {"response": response.text}

    except Exception as e:
        raise HTTPException(500, str(e))


# Chat API
@app.post("/chat")
def chat(request: ChatRequest):

    if client is None:
        raise HTTPException(500, "Gemini API key is missing")

    if not request.message.strip():
        raise HTTPException(400, "Message cannot be empty")

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=request.message
        )

        return {"response": response.text}

    except Exception as e:
        raise HTTPException(500, str(e))
