from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from controller import ChatbotController
import uvicorn

app = FastAPI(title="RAG Chat Evaluator Bot API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the controller
controller = ChatbotController()

class ChatRequest(BaseModel):
    message: str
    history: Optional[List[Dict[str, str]]] = []
    recorded_emails: Optional[List[str]] = []

class ChatResponse(BaseModel):
    reply: str
    recorded_emails: List[str]

@app.get("/")
async def root():
    return {"message": "RAG Chat Evaluator Bot API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        reply, recorded_emails = controller.get_response(
            message=request.message,
            history=request.history,
            recorded_emails=set(request.recorded_emails)
        )
        
        return ChatResponse(
            reply=reply,
            recorded_emails=list(recorded_emails)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)