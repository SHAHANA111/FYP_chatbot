import json
import os
import pickle
from langchain.docstore.document import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

# Load data
data_files = ["data/FinalFee.jsonl", "data/fullfinal.jsonl"]
docs = []

for file in data_files:
    with open(file, "r", encoding="utf-8") as f:
        for line in f:
            try:
                data = json.loads(line.strip())
                q, a = data.get("question", "").strip(), data.get("answer", "").strip()
                if q and a:
                    docs.append(Document(page_content=f"Q: {q}\nA: {a}"))
            except Exception as e:
                print(f"Skipping line due to error: {e}")

# Split text
text_splitter = RecursiveCharacterTextSplitter(chunk_size=400, chunk_overlap=50)
split_docs = text_splitter.split_documents(docs)

# Create vectorstore
embedding_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
vectorstore = FAISS.from_documents(split_docs, embedding_model)

# Save vectorstore
save_path = "faiss_store"
vectorstore.save_local(save_path)

# Save extra parts
with open(os.path.join(save_path, "docstore.pkl"), "wb") as f:
    pickle.dump(vectorstore.docstore, f)

with open(os.path.join(save_path, "metadata.pkl"), "wb") as f:
    pickle.dump(vectorstore.index_to_docstore_id, f)

print(f"✅ Vectorstore saved to {save_path}")
