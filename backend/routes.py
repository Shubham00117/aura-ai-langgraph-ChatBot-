import json
from typing import List
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from langchain_core.messages import HumanMessage
from backend.graph import chatbot

router = APIRouter()

class ChatMessage(BaseModel):
    role: str
    content: str

# Data structure for incoming requests
class ChatRequest(BaseModel):
    session_id: str
    messages: List[ChatMessage] # Accepts full history from frontend
    model: str = "llama-3.1-8b-instant"

async def stream_ai_response(request: ChatRequest):
    """
    Runs the LangGraph and streams the output token by token.
    Uses Server-Sent Events (SSE) format.
    """
    config = {
        "configurable": {
            "thread_id": request.session_id,
            "model": request.model
        }
    }
    
    try:
        # Extract only the latest user message to send to LangGraph.
        # LangGraph manages memory internally via thread_id, so we only need to "push" the new input.
        last_user_message = request.messages[-1].content if request.messages else ""
        
        # Stream events from the chatbot instance
        async for event in chatbot.astream_events(
            {"messages": [HumanMessage(content=last_user_message)]}, 
            config=config, 
            version="v2"
        ):
            # We only care about model output tokens
            if event["event"] == "on_chat_model_stream":
                chunk = event["data"]["chunk"]
                if chunk.content:
                    yield f"data: {json.dumps({'content': chunk.content})}\n\n"
                    
        # SSE termination signal
        yield "data: [DONE]\n\n"
        
    except Exception as e:
        yield f"data: {json.dumps({'error': str(e)})}\n\n"

@router.post("/chat")
async def chat_endpoint(request: ChatRequest):
    """Main endpoint for the chatbot interface."""
    return StreamingResponse(
        stream_ai_response(request), 
        media_type="text/event-stream"
    )
