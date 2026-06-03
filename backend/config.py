"""
Configuration module for the RAG pipeline.
Centralized constants and environment variables.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ==================== MODEL CONFIGURATION ====================
# Embedding model - stronger than before (all-MiniLM was too weak)
EMBEDDING_MODEL_NAME = os.getenv(
    "EMBEDDING_MODEL", 
    "sentence-transformers/all-mpnet-base-v2"  # Better accuracy than all-MiniLM
)

# LLM Model - upgraded from flan-t5-base
LLM_MODEL_ID = os.getenv(
    "LLM_MODEL_ID",
    "mistralai/Mistral-7B-Instruct-v0.2"  # Much better than flan-t5-base
)

# ==================== VECTORSTORE CONFIGURATION ====================
FAISS_STORE_PATH = os.getenv("FAISS_STORE_PATH", "faiss_store")

# Chunk settings - larger chunks preserve context better
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1000"))  # Was 400, now 1000
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "200"))  # Was 50, now 200

# ==================== RETRIEVER CONFIGURATION ====================
RETRIEVER_K = int(os.getenv("RETRIEVER_K", "10"))  # Was 5, now 10 - get more context
RETRIEVER_SCORE_THRESHOLD = float(os.getenv("RETRIEVER_SCORE_THRESHOLD", "0.5"))

# ==================== LLM GENERATION CONFIGURATION ====================
MAX_NEW_TOKENS = int(os.getenv("MAX_NEW_TOKENS", "512"))
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))  # Was 0.3 (too cold), now 0.7
TOP_P = float(os.getenv("TOP_P", "0.9"))

# ==================== LOGGING CONFIGURATION ====================
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", "chatbot.log")

# ==================== DATA CONFIGURATION ====================
DATA_FILES = [
    os.getenv("DATA_FILE_1", "data/FinalFee.jsonl"),
    os.getenv("DATA_FILE_2", "data/fullfinal.jsonl")
]

# ==================== API CONFIGURATION ====================
API_PORT = int(os.getenv("API_PORT", "8000"))
API_HOST = os.getenv("API_HOST", "0.0.0.0")

# CORS settings
ALLOWED_ORIGINS = os.getenv(
    "ALLOWED_ORIGINS",
    "http://localhost:5173,http://localhost:3000"
).split(",")

# ==================== ERROR HANDLING ====================
DEFAULT_ERROR_MESSAGE = "I encountered an error while processing your question. Please try again."
NO_RESULTS_MESSAGE = "I couldn't find relevant information about this topic. Please try rephrasing your question."
TRANSLATION_ERROR_MESSAGE = "There was an issue translating your question. Falling back to English."
