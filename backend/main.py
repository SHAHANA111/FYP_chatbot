import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from backend.rag_pipeline import get_answer

app = FastAPI()

# Allow CORS (so React can talk to this API)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic schema for incoming request
class Query(BaseModel):
    question: str


@app.get("/chat", name="hey")
def hello():
    greet = "hello"
    return greet

@app.post("/chat")
async def chat(query: Query):
    answer = get_answer(query.question)
    # answer = "This is a dummy answer for now" 
    return {"answer": answer}


