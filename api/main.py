from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(
    title="FRANKY AI API",
    description="AI API created by KHRAWKUPAR LYNGKHOI",
    version="1.0.0"
)

class ChatRequest(BaseModel):
    message: str

@app.get("/")
def home():
    return {
        "name": "FRANKY AI",
        "message": "Welcome to FRANKY AI API",
        "creator": "KHRAWKUPAR LYNGKHOI",
        "status": "online"
    }

@app.post("/v1/chat")
def chat(request: ChatRequest):
    return {
        "model": "franky-ai",
        "reply": "Phi la phah jingkylli sha FRANKY AI: " + request.message
    }
