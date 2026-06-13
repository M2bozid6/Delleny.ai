import os
import traceback
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from langchain_google_genai import (
    ChatGoogleGenerativeAI,
    GoogleGenerativeAIEmbeddings,
)
from langchain_community.vectorstores import FAISS

load_dotenv()

app = Flask(__name__)
CORS(app)

EMBEDDING_MODEL = "models/gemini-embedding-001"

try:
    embeddings = GoogleGenerativeAIEmbeddings(
        model=EMBEDDING_MODEL
    )

    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.3,
    )

    vectorstore = FAISS.load_local(
        "faiss_index",
        embeddings,
        allow_dangerous_deserialization=True,
    )

    print("System Ready: FAISS index loaded successfully.")

except Exception as e:
    print("Initialization Error:")
    traceback.print_exc()
    raise e


@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()

        if not data:
            return jsonify({"error": "No JSON data received"}), 400

        user_message = data.get("query") or data.get("message")

        if not user_message:
            return jsonify({"error": "No message provided"}), 400

        print(f"User Question: {user_message}")

        # البحث في FAISS
        docs = vectorstore.similarity_search(
            user_message,
            k=4,
        )

        print(f"Retrieved {len(docs)} documents")

        context = "\n\n".join(
            [doc.page_content for doc in docs]
        )

        prompt = f"""
You are 'Delleny', a helpful and smart AI assistant for Delta University.

Answer the user's question based ONLY on the context below.
Do not make up information.

If the answer is not in the context, politely say that you don't know,
but offer to help with other Delta University topics.

Context:
{context}

Question:
{user_message}

Answer:
"""

        response = llm.invoke(prompt)

        print("Gemini response generated successfully.")

        return jsonify(
            {
                "reply": response.content,
            }
        )

    except Exception as e:
        print("\n========== ERROR ==========")
        traceback.print_exc()
        print("===========================\n")

        return jsonify(
            {
                "error": str(e),
            }
        ), 500


@app.route("/", methods=["GET"])
def home():
    return jsonify(
        {
            "status": "Backend is running",
        }
    )


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True,
    )
