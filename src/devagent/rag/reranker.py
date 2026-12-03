_model = None


def _ensure_model():
    global _model
    if _model is None:
        from sentence_transformers import CrossEncoder
        _model = CrossEncoder("BAAI/bge-reranker-base")
    return _model

def rerank(query:str, docs:list[dict], top_k:int) -> list[dict]:
    if not docs:
        return []

    model = _ensure_model()
    pair = [[query, d["content"]] for d in docs]
    score = model.predict(pair)

    for doc, score in zip(docs, score):
        doc["rerank_score"] = float(score)

    ranked = sorted(docs, key=lambda x: x["rerank_score"], reverse=True)
    return ranked[:top_k]


