import os


def _get_store():
    import chromadb
    from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

    persist_dir = "./data/vector_db"
    os.makedirs(persist_dir, exist_ok=True)
    client = chromadb.PersistentClient(path=persist_dir)
    embedding = SentenceTransformerEmbeddingFunction(
        model_name="BAAI/bge-small-zh-v1.5"
    )
    return client.get_or_create_collection(
        name="memory_knowledge",
        embedding_function=embedding,
    )


def add_memory(text:str, metadata: dict):
    col = _get_store()
    mem_id = f"mem-{col.count() + 1}-{abs(hash(text)) % 100000}"
    col.add(ids=[mem_id], documents=[text], metadatas=[metadata])

def search_memory(query:str, top_k:int=3):
    col = _get_store()
    res = col.query(
        query_texts=[query],
        n_results=top_k,
    )
    out = []
    for i in range(len(res["documents"][0])):
        out.append({
            "text": res["documents"][0][i],
            "meta": res["metadatas"][0][i],
        })
    return out

