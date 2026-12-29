from app.rag import answer, build_index, load_documents, retrieve

QUESTIONS = [
    ("how long do refunds take to reach my bank", True),
    ("how do I reset my password if the email never arrives", True),
    ("how long does express delivery take", True),
    ("can I change my payment method for a refund", False),
    ("what is the weather in Paris", False),
]

index = build_index(load_documents())

for question, expected in QUESTIONS:
    top_chunk, top_score = retrieve(question, index, top_k=1)[0]
    result = answer(question, index)
    correct = result["found"] == expected
    print(f"Q: {question}")
    print(f"  top source: {top_chunk.source} (score {top_score:.2f})")
    print(f"  found: {result['found']}  expected: {expected}  {'OK' if correct else 'MISS'}")
    print(f"  answer: {result['answer'][:120]}")
    print()