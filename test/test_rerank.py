from devagent.rag.vector_store import vector_store

if __name__ == "__main__":
    q = "配置文件和环境变量是怎么读取的"
    results = vector_store.search(q, top_k=3)
    for i, r in enumerate(results, 1):
        print(f"--- {i} | {r['file_path']} | rerank={r.get('rerank_score', '-'):.3f}")
        print(r["content"][:120])