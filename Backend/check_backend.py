import json
from pathlib import Path

from app.rag_engine import RAGEngine


def main() -> None:
    data_path = Path(__file__).resolve().parent / 'data' / 'delta_ai_rag_ready.jsonl'
    rag = RAGEngine(str(data_path))
    questions = [
        'ازاي أفعل الإيميل الجامعي؟',
        'فين مكتب العميد؟',
        'هل في ترم صيفي؟',
        'اللاب لازم يكون كام رام؟',
        'سؤال خارج قاعدة البيانات تماما',
    ]
    for q in questions:
        results = rag.retrieve(q, top_k=3)
        best = results[0] if results else None
        print('=' * 80)
        print('Q:', q)
        if best:
            print('Score:', round(best['score'], 4))
            print('Canonical:', best['doc'].get('canonical_question'))
            print('Answer:', best['doc'].get('answer'))
        else:
            print('No result')


if __name__ == '__main__':
    main()
