import os
import json
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from dotenv import load_dotenv

load_dotenv()

def create_vector_db():
    # Path to your JSONL file
    file_path = 'data/delta_ai_rag_ready.jsonl'
    
    if not os.path.exists(file_path):
        print(f"Error: Could not find {file_path}")
        return

    documents = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    data = json.loads(line)
                    # Combine fields for better retrieval context
                    content = f"Context: {data.get('context', '')}\nQuestion: {data.get('question', '')}\nAnswer: {data.get('answer', '')}"
                    documents.append(Document(page_content=content))
    except Exception as e:
        print(f"Error reading file: {e}")
        return

    if not documents:
        print("Error: No documents found in the file.")
        return

    # Initialize Gemini Embeddings
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
    
    # Create and save FAISS index
    vectorstore = FAISS.from_documents(documents, embeddings)
    vectorstore.save_local("faiss_index")
    print("Success: Vector database created from JSONL with Gemini Embeddings.")

if __name__ == "__main__":
    create_vector_db()