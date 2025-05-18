🪜 STEP-BY-STEP GUIDE
✅ Step 1: Install Required Tools
📌 Prerequisites
Make sure you have:
Python 3.10+ installed (check with python --version)
VS Code installed
Git installed (optional but helpful)

Virtual Environment (venv) knowledge

🔧 Step 2: Setup VS Code Project
Create a Project Folder

bash
Copy
Edit
mkdir gcuf_chatbot
cd gcuf_chatbot
Open Folder in VS Code

Run: code . (opens VS Code in this folder)

Create Virtual Environment
python -m uvicorn backend.main:app --reload

bash
python -m venv venv
venv\Scripts\activate  # on Windows
source venv/bin/activate  # on Mac/Linux

Install Required Packages
Create a file named requirements.txt and add:

txt
langchain
langchain-community
langchain-huggingface
transformers
faiss-cpu
streamlit

Then run:
pip install -r requirements.txt

📁 Step 3: Create File Structure
gcuf_chatbot/
│
├── backend/
│   ├── build_vectorstore.py
│   └── rag_pipeline.py
│
├── data/
│   ├── FinalFee.jsonl
│   └── fullfinal.jsonl
│
├── faiss_store/  ← embeddings will be saved here
│
├── app.py  ← Streamlit frontend
├── requirements.txt
└── README.md


🧠 Step 4: Convert Colab Code to Local Python Files
✅ backend/build_vectorstore.py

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


Run this once to generate the vector store:

bash
python backend/build_vectorstore.py

✅ backend/rag_pipeline.py
python

from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline
from langchain.llms import HuggingFacePipeline
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

# Load embedding model and vectorstore
embedding_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
vectorstore = FAISS.load_local("faiss_store", embeddings=embedding_model, allow_dangerous_deserialization=True)
retriever = vectorstore.as_retriever(search_kwargs={"k": 5})

# Load LLM
model_id = "google/flan-t5-base"
tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForSeq2SeqLM.from_pretrained(model_id)
pipe = pipeline("text2text-generation", model=model, tokenizer=tokenizer, max_new_tokens=512, temperature=0.3)
llm = HuggingFacePipeline(pipeline=pipe)

# Prompt template
def build_prompt(context, question):
    return f"""You are a helpful assistant for GCUF University Admissions.

Only use the following context to answer the question. Do NOT make up any answer.

Context:
{context}

Question: {question}

Answer:"""

# Main inference function
def get_answer(question):
    docs = retriever.get_relevant_documents(question)
    context = "\n\n".join([doc.page_content for doc in docs])
    prompt = build_prompt(context, question)
    return llm(prompt).strip()



🎨 Step 5: Create Frontend with Streamlit (app.py)
python

import streamlit as st
from backend.rag_pipeline import get_answer

st.set_page_config(page_title="GCUF Admission Chatbot", layout="centered")

st.title("🎓 GCUF Admission Chatbot")
st.markdown("Ask any question about **GCUF admissions**!")

user_input = st.text_input("Your Question", "")

if st.button("Ask") and user_input:
    with st.spinner("Thinking..."):
        response = get_answer(user_input)
        st.success(response)


▶️ Step 6: Run the App Locally
bash

streamlit run app.py
Your chatbot will now run at http://localhost:8501.

⏰ ESTIMATED TIME
Task	Time
VS Code + Setup	15 mins
Backend Conversion	25 mins
Frontend (Streamlit)	15 mins
Testing & Debugging	15-30 mins
Total	~1.5 hours

--------------------------------------------------------------------

using react !!!

folder structure:

chatbot/
├── backend/                      ← Your current backend (keep it)
│   ├── build_vectorstore.py
│   ├── rag_pipeline.py
│   └── main.py                   ← New: FastAPI server
│
├── frontend/                     ← New: Vite React frontend
│   ├── src/
│   └── ...
│
├── auth-server/                  ← New: Node.js server for login
│   ├── index.js
│   └── models/User.js
│
├── faiss_store/
├── data/
├── requirements.txt
└── README.md



backend command to run :
python -m uvicorn backend.main:app --reload 

but before this enable the virtual enviroment using 
venv\Scripts\activate

command for frontend 
npm run dev 

auth-server command(login/registration wala backend)
chatbot/auth-server me ja kr 
npx nodemon server.js


make sure these two are running stimultaneously on two separate terminals

gppgle app passowrd :
jbrg ytqb jsnt alvn
use with or without spaces
