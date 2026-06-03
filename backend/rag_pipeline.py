"""
RAG Pipeline Module
Handles retrieval-augmented generation for the chatbot.
Includes error handling, logging, and optimized model loading.
"""
from typing import List, Dict, Optional
import time
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline
from langchain_community.llms import HuggingFacePipeline
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from googletrans import Translator
from functools import lru_cache

from config import (
    EMBEDDING_MODEL_NAME,
    LLM_MODEL_ID,
    FAISS_STORE_PATH,
    RETRIEVER_K,
    RETRIEVER_SCORE_THRESHOLD,
    MAX_NEW_TOKENS,
    TEMPERATURE,
    TOP_P,
    NO_RESULTS_MESSAGE,
    DEFAULT_ERROR_MESSAGE,
    TRANSLATION_ERROR_MESSAGE,
)
from logger import get_logger

logger = get_logger(__name__)

# Global instances - loaded once, reused
_embedding_model = None
_vectorstore = None
_llm = None
_translator = Translator()


@lru_cache(maxsize=1)
def load_embedding_model() -> HuggingFaceEmbeddings:
    """
    Load and cache the embedding model.
    Uses caching to avoid reloading on every request.
    
    Returns:
        HuggingFaceEmbeddings: Cached embedding model
    """
    global _embedding_model
    if _embedding_model is None:
        logger.info(f"Loading embedding model: {EMBEDDING_MODEL_NAME}")
        try:
            _embedding_model = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL_NAME)
            logger.info("✅ Embedding model loaded successfully")
        except Exception as e:
            logger.error(f"❌ Failed to load embedding model: {str(e)}")
            raise
    return _embedding_model


def load_vectorstore() -> Optional[FAISS]:
    """
    Load and cache the FAISS vectorstore.
    
    Returns:
        FAISS: Loaded vectorstore or None if failed
    """
    global _vectorstore
    if _vectorstore is None:
        logger.info(f"Loading vectorstore from: {FAISS_STORE_PATH}")
        try:
            embedding_model = load_embedding_model()
            _vectorstore = FAISS.load_local(
                FAISS_STORE_PATH,
                embeddings=embedding_model,
                allow_dangerous_deserialization=True
            )
            logger.info("✅ Vectorstore loaded successfully")
        except FileNotFoundError:
            logger.error(f"❌ Vectorstore not found at {FAISS_STORE_PATH}")
            logger.info("💡 Run: python backend/build_vectorstore.py to create it")
            return None
        except Exception as e:
            logger.error(f"❌ Failed to load vectorstore: {str(e)}")
            return None
    return _vectorstore


def load_llm() -> Optional[HuggingFacePipeline]:
    """
    Load and cache the LLM model.
    
    Returns:
        HuggingFacePipeline: Loaded LLM or None if failed
    """
    global _llm
    if _llm is None:
        logger.info(f"Loading LLM model: {LLM_MODEL_ID}")
        try:
            tokenizer = AutoTokenizer.from_pretrained(LLM_MODEL_ID)
            model = AutoModelForSeq2SeqLM.from_pretrained(LLM_MODEL_ID)
            
            pipe = pipeline(
                "text2text-generation",
                model=model,
                tokenizer=tokenizer,
                max_new_tokens=MAX_NEW_TOKENS,
                temperature=TEMPERATURE,
                top_p=TOP_P,
            )
            _llm = HuggingFacePipeline(pipeline=pipe)
            logger.info("✅ LLM model loaded successfully")
        except Exception as e:
            logger.error(f"❌ Failed to load LLM model: {str(e)}")
            raise
    return _llm


def build_prompt(context: str, question: str) -> str:
    """
    Build the prompt for the LLM.
    
    Args:
        context: Retrieved context from vectorstore
        question: User's question
        
    Returns:
        str: Formatted prompt
    """
    return f"""You are a helpful assistant for GCUF University Admissions.

Only use the following context to answer the question. Do NOT make up any answer.
If the context doesn't contain relevant information, say "I don't have this information."

Context:
{context}

Question: {question}

Answer:"""


def translate_text(text: str, src_lang: str, dest_lang: str) -> tuple:
    """
    Translate text from source to destination language.
    
    Args:
        text: Text to translate
        src_lang: Source language code
        dest_lang: Destination language code
        
    Returns:
        tuple: (translated_text, success_flag)
    """
    try:
        result = _translator.translate(text, src_lang=src_lang, dest_lang=dest_lang)
        return result.text, True
    except Exception as e:
        logger.warning(f"⚠️ Translation failed: {str(e)}")
        return text, False


def get_answer(question: str) -> str:
    """
    Generate an answer using the RAG pipeline with comprehensive error handling.
    
    Args:
        question: User's question
        
    Returns:
        str: Generated answer or error message
        
    Process:
        1. Detect language and translate if needed
        2. Retrieve relevant documents from vectorstore
        3. Generate answer using LLM
        4. Translate back to original language
    """
    start_time = time.time()
    
    try:
        # ==================== STEP 1: LANGUAGE DETECTION ====================
        logger.info(f"Processing question: {question[:50]}...")
        
        try:
            detected_lang = _translator.detect(question).lang
            logger.debug(f"Detected language: {detected_lang}")
        except Exception as e:
            logger.warning(f"⚠️ Language detection failed: {str(e)}")
            logger.info(TRANSLATION_ERROR_MESSAGE)
            detected_lang = 'en'
        
        # ==================== STEP 2: TRANSLATE TO ENGLISH ====================
        if detected_lang != 'en':
            logger.debug(f"Translating from {detected_lang} to English")
            question_en, translate_success = translate_text(question, detected_lang, 'en')
            if not translate_success:
                question_en = question
        else:
            question_en = question
        
        # ==================== STEP 3: LOAD VECTORSTORE ====================
        vectorstore = load_vectorstore()
        if vectorstore is None:
            logger.error("❌ Vectorstore not available")
            return DEFAULT_ERROR_MESSAGE
        
        # ==================== STEP 4: RETRIEVE DOCUMENTS ====================
        retriever = vectorstore.as_retriever(
            search_kwargs={
                "k": RETRIEVER_K,
                "score_threshold": RETRIEVER_SCORE_THRESHOLD
            }
        )
        
        logger.debug(f"Retrieving top {RETRIEVER_K} documents")
        docs = retriever.get_relevant_documents(question_en)
        
        if not docs:
            logger.warning("⚠️ No relevant documents found")
            return NO_RESULTS_MESSAGE
        
        logger.debug(f"Retrieved {len(docs)} documents")
        
        # ==================== STEP 5: BUILD CONTEXT ====================
        context = "\n\n".join([doc.page_content for doc in docs])
        logger.debug(f"Context length: {len(context)} characters")
        
        # ==================== STEP 6: LOAD LLM ====================
        llm = load_llm()
        if llm is None:
            logger.error("❌ LLM not available")
            return DEFAULT_ERROR_MESSAGE
        
        # ==================== STEP 7: GENERATE ANSWER ====================
        logger.debug("Generating answer with LLM")
        prompt = build_prompt(context, question_en)
        answer_en = llm(prompt).strip()
        
        if not answer_en:
            logger.warning("⚠️ LLM generated empty response")
            return DEFAULT_ERROR_MESSAGE
        
        logger.debug(f"Answer generated: {answer_en[:50]}...")
        
        # ==================== STEP 8: TRANSLATE BACK ====================
        if detected_lang != 'en':
            logger.debug(f"Translating answer back to {detected_lang}")
            answer_translated, translate_success = translate_text(
                answer_en, 'en', detected_lang
            )
            final_answer = answer_translated if translate_success else answer_en
        else:
            final_answer = answer_en
        
        # ==================== SUCCESS ====================
        elapsed_time = time.time() - start_time
        logger.info(f"✅ Answer generated successfully in {elapsed_time:.2f}s")
        
        return final_answer
        
    except Exception as e:
        elapsed_time = time.time() - start_time
        logger.error(f"❌ Unexpected error in get_answer: {str(e)}", exc_info=True)
        return DEFAULT_ERROR_MESSAGE


def get_pipeline_status() -> Dict[str, bool]:
    """
    Check if all pipeline components are available.
    
    Returns:
        dict: Status of embedding model, vectorstore, and LLM
    """
    return {
        "embedding_model": _embedding_model is not None,
        "vectorstore": _vectorstore is not None,
        "llm": _llm is not None,
    }
