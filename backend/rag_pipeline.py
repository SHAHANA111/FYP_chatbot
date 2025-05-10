from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline
from langchain_community.llms import HuggingFacePipeline
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from googletrans import Translator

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

# Translator
translator = Translator()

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
    # Detect language
    detected_lang = translator.detect(question).lang

    # Translate to English if needed
    if detected_lang != 'en':
        question_en = translator.translate(question, src=detected_lang, dest='en').text
    else:
        question_en = question

    # Search and generate answer
    docs = retriever.get_relevant_documents(question_en)
    context = "\n\n".join([doc.page_content for doc in docs])
    prompt = build_prompt(context, question_en)
    answer_en = llm(prompt).strip()

    # Translate answer back if needed
    if detected_lang != 'en':
        answer_translated = translator.translate(answer_en, src='en', dest=detected_lang).text
        return answer_translated
    else:
        return answer_en
