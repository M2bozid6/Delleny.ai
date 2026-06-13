from __future__ import annotations

from typing import List

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAI

from app.config import settings
from app.rag_engine import RAGEngine
from app.schemas import AskRequest, AskResponse, SourceItem

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

rag = RAGEngine(settings.data_path)
openai_client = OpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None

SYSTEM_PROMPT = """
أنت مساعد ذكي خاص بكلية الذكاء الاصطناعي بجامعة الدلتا.
أجب فقط بناءً على المعلومات الموجودة في السياق المسترجع.
لو السياق لا يحتوي إجابة واضحة أو كافية، قل بالنص:
المعلومة دي مش متوفرة عندي حاليًا.
اكتب الرد بالعربية البسيطة والواضحة.
لا تضف معلومات من عندك.
""".strip()


def generate_answer_with_openai(question: str, context_items: List[dict]) -> str:
    if not openai_client:
        raise RuntimeError("OpenAI client is not configured.")

    context_blocks = []
    for idx, item in enumerate(context_items, start=1):
        doc = item["doc"]
        context_blocks.append(
            f"مرجع {idx}:\n"
            f"intent: {doc.get('intent', '')}\n"
            f"variation_group: {doc.get('variation_group', '')}\n"
            f"canonical_question: {doc.get('canonical_question', '')}\n"
            f"answer: {doc.get('answer', '')}"
        )
    context_text = "\n\n".join(context_blocks)

    response = openai_client.responses.create(
        model=settings.openai_model,
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"سؤال المستخدم: {question}\n\n"
                    f"السياق المسترجع:\n{context_text}\n\n"
                    "أجب اعتمادًا على هذا السياق فقط."
                ),
            },
        ],
    )
    return response.output_text.strip()


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "documents_loaded": len(rag.docs),
        "openai_enabled": bool(openai_client) and settings.enable_openai_generation,
        "model": settings.openai_model,
    }


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest) -> AskResponse:
    question = req.question.strip()
    if not question:
        return AskResponse(answer="من فضلك اكتب سؤال واضح.", found=False, confidence=0.0)

    retrieved = rag.retrieve(question, top_k=min(req.top_k, settings.max_context_items))
    if not retrieved:
        return AskResponse(answer="المعلومة دي مش متوفرة عندي حاليًا.", found=False, confidence=0.0)

    best = retrieved[0]
    best_doc = best["doc"]
    confidence = float(best["score"])
    sources = [SourceItem(**src) for src in rag.compact_sources(retrieved)]

    if confidence < settings.min_confidence:
        return AskResponse(
            answer="المعلومة دي مش متوفرة عندي حاليًا.",
            found=False,
            confidence=confidence,
            matched_intent=best_doc.get("intent"),
            variation_group=best_doc.get("variation_group"),
            canonical_question=best_doc.get("canonical_question"),
            sources=sources,
        )

    if openai_client and settings.enable_openai_generation:
        try:
            answer = generate_answer_with_openai(question, retrieved)
        except Exception:
            answer = str(best_doc.get("answer", "المعلومة دي مش متوفرة عندي حاليًا."))
    else:
        answer = str(best_doc.get("answer", "المعلومة دي مش متوفرة عندي حاليًا."))

    return AskResponse(
        answer=answer,
        found=True,
        confidence=confidence,
        matched_intent=best_doc.get("intent"),
        variation_group=best_doc.get("variation_group"),
        canonical_question=best_doc.get("canonical_question"),
        sources=sources,
    )
