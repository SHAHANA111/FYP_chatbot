"""
Vectorstore Builder Module
Creates and saves the FAISS vectorstore from JSON data.
"""
import json
import os
from typing import List
from langchain.docstore.document import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

from config import (
    EMBEDDING_MODEL_NAME,
    FAISS_STORE_PATH,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    DATA_FILES,
)
from logger import get_logger

logger = get_logger(__name__)


def load_documents() -> List[Document]:
    """
    Load documents from JSONL files.
    
    Returns:
        List[Document]: List of loaded documents
    """
    docs = []
    total_lines = 0
    skipped_lines = 0
    
    for file_path in DATA_FILES:
        if not os.path.exists(file_path):
            logger.warning(f"⚠️ File not found: {file_path}")
            continue
        
        logger.info(f"Loading documents from: {file_path}")
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                for line_num, line in enumerate(f, 1):
                    total_lines += 1
                    try:
                        data = json.loads(line.strip())
                        question = data.get("question", "").strip()
                        answer = data.get("answer", "").strip()
                        
                        if question and answer:
                            # Format: Q: {question}\nA: {answer}
                            content = f"Q: {question}\nA: {answer}"
                            doc = Document(page_content=content)
                            docs.append(doc)
                        else:
                            logger.debug(f"Line {line_num}: Empty question or answer")
                            skipped_lines += 1
                    except json.JSONDecodeError as e:
                        logger.debug(f"Line {line_num}: JSON parsing error: {str(e)}")
                        skipped_lines += 1
                    except Exception as e:
                        logger.debug(f"Line {line_num}: Unexpected error: {str(e)}")
                        skipped_lines += 1
            
            logger.info(f"✅ Loaded {len(docs)} documents from {file_path}")
        
        except Exception as e:
            logger.error(f"❌ Error reading file {file_path}: {str(e)}")
    
    logger.info(f"📊 Summary: {len(docs)} documents loaded, {skipped_lines} lines skipped")
    
    if not docs:
        logger.error("❌ No documents loaded! Check your data files.")
        raise ValueError("No valid documents found in data files")
    
    return docs


def build_and_save_vectorstore() -> None:
    """
    Build vectorstore from documents and save to disk.
    
    Process:
        1. Load documents from JSON files
        2. Split documents into chunks
        3. Create embeddings
        4. Build FAISS vectorstore
        5. Save to disk
    """
    try:
        # ==================== STEP 1: LOAD DOCUMENTS ====================
        logger.info("=" * 60)
        logger.info("STARTING VECTORSTORE BUILD")
        logger.info("=" * 60)
        
        docs = load_documents()
        
        # ==================== STEP 2: SPLIT DOCUMENTS ====================
        logger.info(f"Splitting documents (chunk_size={CHUNK_SIZE}, overlap={CHUNK_OVERLAP})")
        
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
            separators=["\n\n", "\n", ". ", " ", ""]  # Smart splitting
        )
        
        split_docs = text_splitter.split_documents(docs)
        logger.info(f"✅ Split into {len(split_docs)} chunks")
        
        # ==================== STEP 3: CREATE EMBEDDINGS ====================
        logger.info(f"Loading embedding model: {EMBEDDING_MODEL_NAME}")
        embedding_model = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL_NAME)
        logger.info("✅ Embedding model loaded")
        
        # ==================== STEP 4: BUILD VECTORSTORE ====================
        logger.info("Building FAISS vectorstore...")
        vectorstore = FAISS.from_documents(split_docs, embedding_model)
        logger.info(f"✅ Vectorstore created with {len(split_docs)} vectors")
        
        # ==================== STEP 5: SAVE VECTORSTORE ====================
        logger.info(f"Saving vectorstore to: {FAISS_STORE_PATH}")
        
        # Create directory if it doesn't exist
        os.makedirs(FAISS_STORE_PATH, exist_ok=True)
        
        vectorstore.save_local(FAISS_STORE_PATH)
        logger.info(f"✅ Vectorstore saved successfully")
        
        # ==================== SUCCESS ====================
        logger.info("=" * 60)
        logger.info("✅ VECTORSTORE BUILD COMPLETE")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"❌ Failed to build vectorstore: {str(e)}", exc_info=True)
        raise


if __name__ == "__main__":
    try:
        build_and_save_vectorstore()
    except Exception as e:
        logger.error(f"Build failed: {str(e)}")
        exit(1)
