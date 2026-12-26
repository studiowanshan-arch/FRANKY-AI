from fastapi import FastAPI
from pydantic import BaseModel

from api.engine import answer_question, test_model, model_ready

app = FastAPI(
    title="FRANKY AI API",
    description="Created by KHRAWKUPAR LYNGKHOI",
    version="3.0.0"
)

class ChatRequest(BaseModel):
    message: str

@app.get("/")
def home():
    return {
        "name": "FRANKY AI",
        "creator": "KHRAWKUPAR LYNGKHOI",
        "status": "online",
        "knowledge": "121 Q&A",
        "torchscript_model": model_ready
    }

@app.post("/v1/chat")
def chat(request: ChatRequest):
    return answer_question(request.message)

@app.post("/v1/model-test")
def model_test(request: ChatRequest):
    return test_model(request.message)
