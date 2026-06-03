"""
FastAPI Backend Server
Serves the RAG pipeline through REST API endpoints.
"""
import uvicorn
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Optional
import time

from rag_pipeline import get_answer, get_pipeline_status
from config import API_PORT, API_HOST, ALLOWED_ORIGINS
from logger import get_logger

logger = get_logger(__name__)

# ==================== FASTAPI APP SETUP ====================
app = FastAPI(
    title="GCUF Chatbot API",
    description="RAG-based chatbot for GCUF University admissions",
    version="1.0.0"
)

# ==================== CORS MIDDLEWARE ====================
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== REQUEST/RESPONSE MODELS ====================
class ChatQuery(BaseModel):
    """Request model for chat queries"""
    question: str = Field(..., min_length=1, max_length=500, description="User's question")
    language: Optional[str] = Field(None, description="Optional: language code (auto-detected if not provided)")


class ChatResponse(BaseModel):
    """Response model for chat"""
    question: str
    answer: str
    response_time: float


class ErrorResponse(BaseModel):
    """Error response model"""
    error: str
    status_code: int


# ==================== MIDDLEWARE ====================
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all incoming requests"""
    start_time = time.time()
    
    logger.info(f"📨 {request.method} {request.url.path}")
    
    try:
        response = await call_next(request)
        process_time = time.time() - start_time
        logger.info(f"✅ {request.method} {request.url.path} - {response.status_code} ({process_time:.2f}s)")
        return response
    except Exception as e:
        logger.error(f"❌ Error processing {request.method} {request.url.path}: {str(e)}")
        raise


# ==================== HEALTH CHECK ENDPOINTS ====================
@app.get("/health", tags=["Health"])
async def health_check() -> dict:
    """
    Health check endpoint.
    
    Returns:
        dict: Status of the API
    """
    return {
        "status": "🟢 OK",
        "message": "API is running"
    }


@app.get("/status", tags=["Health"])
async def pipeline_status() -> dict:
    """
    Check pipeline component status.
    
    Returns:
        dict: Status of embedding model, vectorstore, and LLM
    """
    status = get_pipeline_status()
    
    all_ready = all(status.values())
    
    return {
        "status": "🟢 READY" if all_ready else "🟡 PARTIAL",
        "components": {
            "embedding_model": "✅" if status.get("embedding_model") else "❌",
            "vectorstore": "✅" if status.get("vectorstore") else "❌",
            "llm": "✅" if status.get("llm") else "❌",
        }
    }


# ==================== CHAT ENDPOINTS ====================
@app.post("/chat", response_model=ChatResponse, tags=["Chat"])
async def chat(query: ChatQuery) -> ChatResponse:
    """
    Chat endpoint for asking questions about GCUF admissions.
    
    Args:
        query: ChatQuery containing the question
        
    Returns:
        ChatResponse with the answer
        
    Raises:
        HTTPException: If answer generation fails
    """
    start_time = time.time()
    
    try:
        logger.info(f"Processing query: {query.question[:50]}...")
        
        # Get answer from RAG pipeline
        answer = get_answer(query.question)
        
        response_time = time.time() - start_time
        
        return ChatResponse(
            question=query.question,
            answer=answer,
            response_time=response_time
        )
    
    except Exception as e:
        logger.error(f"❌ Error in chat endpoint: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Failed to generate answer. Please try again."
        )


@app.get("/chat", tags=["Chat"])
async def chat_get() -> dict:
    """
    GET endpoint for health check (can be ignored).
    """
    return {
        "message": "Use POST /chat to ask questions",
        "example": {
            "question": "What are the admission requirements?"
        }
    }


# ==================== ERROR HANDLERS ====================
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions"""
    logger.error(f"HTTP Exception: {exc.status_code} - {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail, "status_code": exc.status_code}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "status_code": 500}
    )


# ==================== STARTUP/SHUTDOWN EVENTS ====================
@app.on_event("startup")
async def startup_event():
    """Run on server startup"""
    logger.info("🚀 Starting FastAPI server...")
    logger.info(f"📍 API available at http://{API_HOST}:{API_PORT}")
    logger.info("💡 Check /docs for interactive API documentation")


@app.on_event("shutdown")
async def shutdown_event():
    """Run on server shutdown"""
    logger.info("🛑 Shutting down FastAPI server...")


# ==================== MAIN ====================
if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("GCUF CHATBOT API - Starting")
    logger.info("=" * 60)
    
    uvicorn.run(
        "main:app",
        host=API_HOST,
        port=API_PORT,
        reload=True,
        log_level="info"
    )
