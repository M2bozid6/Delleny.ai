<div align="center">

<img src="https://img.shields.io/badge/Delleny-AI%20Virtual%20Assistant-6C63FF?style=for-the-badge&logoColor=white" alt="Delleny"/>

# 🤖 Delleny — Intelligent Academic Assistant

**AI-powered Virtual Assistant for the Faculty of Artificial Intelligence, Delta University.**  
Built on a precision RAG pipeline, Delleny delivers context-aware, source-grounded answers — separating university-wide bylaws from faculty-specific regulations with zero cross-contamination.

<br/>

![Flutter](https://img.shields.io/badge/Flutter-3.x-02569B?style=flat-square&logo=flutter&logoColor=white)
![Dart](https://img.shields.io/badge/Dart-3.x-0175C2?style=flat-square&logo=dart&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688?style=flat-square&logo=fastapi&logoColor=white)
![Gemini](https://img.shields.io/badge/Google%20Gemini-1.5%20Flash-4285F4?style=flat-square&logo=google&logoColor=white)
![FAISS](https://img.shields.io/badge/FAISS-Vector%20DB-FF6F00?style=flat-square&logo=meta&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

</div>

-----

## ✨ Key Features

- **🧠 Dual-Namespace RAG Routing** — FAISS vector store with strict metadata filtering isolates *General University Bylaws* from *Faculty of AI Regulations*, preventing context bleed and ensuring answer precision.
- **⚡ Gemini 2.5 Flash** — Low-latency generative responses via the native Google Generative AI SDK, no third-party wrappers.
- **🏛️ Clean Architecture (Flutter)** — Strict separation of `data`, `domain`, and `presentation` layers; state managed via Provider/Riverpod.
- **💬 ChatGPT-class UI** — Smooth conversational interface with real-time typing indicators, markdown rendering, and auto-scrolling message feed.
- **🔒 Secure by Design** — JWT-based user authentication, full chat history persistence, zero secrets in source (`.env` enforced).
- **🚀 Production-Grade API** — FastAPI async backend with Pydantic validation, structured error handling, and clean endpoint design.

-----

## 📁 Project Structure

```
Delleny/
│
├── Backend/                        # Python · FastAPI · RAG Engine
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/             # Endpoint definitions (chat, auth, history)
│   │   ├── core/
│   │   │   ├── config.py           # Settings loaded from .env
│   │   │   └── security.py         # JWT auth logic
│   │   ├── rag/
│   │   │   ├── embedder.py         # Text → vector embeddings
│   │   │   ├── retriever.py        # FAISS query + metadata filtering
│   │   │   └── generator.py        # Gemini 2.5 Flash response synthesis
│   │   ├── models/                 # Pydantic schemas & DB models
│   │   └── main.py                 # FastAPI app entry point
│   ├── data/
│   │   ├── university_bylaws/      # General university regulation docs
│   │   └── faculty_regulations/    # Faculty of AI specific docs
│   ├── scripts/
│   │   └── ingest.py               # Chunk, embed & index documents into FAISS
│   ├── .env.example                # Environment variable template
│   └── requirements.txt
│
└── mobile/                         # Flutter · Dart · Clean Architecture
    ├── lib/
    │   ├── core/
    │   │   ├── constants/          # App-wide constants & theme tokens
    │   │   ├── errors/             # Failure types & exception handling
    │   │   └── network/            # Dio client & interceptors
    │   ├── features/
    │   │   ├── auth/
    │   │   │   ├── data/           # Auth repository impl & remote datasource
    │   │   │   ├── domain/         # Use cases & repository contracts
    │   │   │   └── presentation/   # Login/Register screens & providers
    │   │   └── chat/
    │   │       ├── data/           # Chat repository impl & remote datasource
    │   │       ├── domain/         # Use cases & message entity
    │   │       └── presentation/   # Chat screen, message bubbles & providers
    │   └── main.dart
    ├── assets/
    └── pubspec.yaml
```

-----

## 🚀 Getting Started

### Prerequisites

|Tool       |Version|
|-----------|-------|
|Python     |≥ 3.11 |
|Flutter SDK|≥ 3.x  |
|Dart SDK   |≥ 3.x  |
|Git        |latest |

-----

### ⚙️ Backend Setup

**1. Navigate to the backend directory:**

```bash
cd Delleny/Backend
```

**2. Create and activate a virtual environment:**

```bash
# Create the venv
python -m venv venv

# Activate on macOS/Linux
source venv/bin/activate

# Activate on Windows
venv\Scripts\activate
```

**3. Install all dependencies:**

```bash
pip install -r requirements.txt
```

**4. Configure environment variables:**

```bash
# Copy the example file
cp .env.example .env
```

Open `.env` and fill in your values:

```env
OPENAI_API_KEY=your_google_gemini_api_key_here
OPENAI_MODEL=gemini-2.5-flash
ENABLE_OPENAI_GENERATION=true
SECRET_KEY=your_jwt_secret_key_here
DATABASE_URL=sqlite:///./delleny.db
```

**5. Ingest documents into the FAISS vector store:**

> Run this once to chunk, embed, and index all documents before starting the server.

```bash
python scripts/ingest.py
```

**6. Start the API server:**

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The API is now live at **`http://localhost:8000`**  
Interactive API docs available at **`http://localhost:8000/docs`**

-----

### 📱 Mobile (Flutter) Setup

**1. Navigate to the mobile directory:**

```bash
cd Delleny/mobile
```

**2. Install Flutter dependencies:**

```bash
flutter pub get
```

**3. Point the app to your running backend:**

Open `lib/core/constants/api_constants.dart` and update the base URL:

```dart
const String kBaseUrl = 'http://localhost:8000'; // or your server IP
```

**4. Run the app:**

```bash
# List available devices
flutter devices

# Run on a specific device or emulator
flutter run

# Run on a specific device ID
flutter run -d <device_id>
```

For a release build:

```bash
flutter build apk --release
```

-----

## 🔑 Environment Variables Reference

|Variable        |Description                                                               |Required|
|----------------|--------------------------------------------------------------------------|--------|
|`GOOGLE_API_KEY`|Google Gemini API key from [Google AI Studio](https://aistudio.google.com)|✅       |
|`SECRET_KEY`    |Random secret string for JWT signing                                      |✅       |
|`DATABASE_URL`  |Database connection string                                                |✅       |


> ⚠️ **Never commit your `.env` file.** It is already listed in `.gitignore`.

-----

## 🏗️ Architecture Overview

```
User Query
    │
    ▼
Flutter Client ──► FastAPI Backend
                        │
                ┌───────┴────────┐
                │   RAG Engine   │
                │                │
                │  FAISS Query   │
                │  + Metadata    │
                │   Filter       │
                │  ┌──────────┐  │
                │  │ Bylaws   │  │
                │  │ Namespace│  │
                │  └──────────┘  │
                │  ┌──────────┐  │
                │  │ Faculty  │  │
                │  │ Namespace│  │
                │  └──────────┘  │
                └───────┬────────┘
                        │
                        ▼
               Gemini 1.5 Flash
                        │
                        ▼
              Grounded Response ──► Client
```

-----

## 📄 License

Distributed under the MIT License. See [`LICENSE`](LICENSE) for details.

-----

<div align="center">

Built with ❤️ for the **Faculty of Artificial Intelligence — Delta University**

</div>