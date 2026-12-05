
import os
import traceback
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from google import genai


# Get project directory
BASE_DIR = Path(__file__).resolve().parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")

# Get Gemini API key
api_key = os.getenv("GEMINI_API_KEY")

# Create Gemini client
client = genai.Client(api_key=api_key) if api_key else None


# Create FastAPI application
app = FastAPI(title="Python AI Chatbot")


# Connect static folder
app.mount(
    "/static",
    StaticFiles(directory=str(BASE_DIR / "static")),
    name="static"
)


# Connect templates folder
templates = Jinja2Templates(
    directory=str(BASE_DIR / "templates")
)


# Chat request model
class ChatRequest(BaseModel):
    message: str


# Display homepage
@app.get("/")
async def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


# Generate AI response
@app.post("/chat")
async def chat(chat_request: ChatRequest):

    # Check API key
    if client is None:
        raise HTTPException(
            status_code=500,
            detail="Gemini API key is missing. Check your .env file."
        )

    # Get user message
    message = chat_request.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Please enter a message."
        )

    try:

        # Send message to Gemini
        response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=message
        )

        # Get AI response
        if not response.text:
            return {
                "reply": "Sorry, I could not generate a response."
            }

        return {
            "reply": response.text
        }

    except Exception as error:

        # Print actual error in terminal
        print("\n========== GEMINI ERROR ==========")
        traceback.print_exc()
        print("==================================\n")

        raise HTTPException(
            status_code=502,
            detail=str(error)
        )
