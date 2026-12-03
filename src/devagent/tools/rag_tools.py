def _get_vector_store():
    # 只有真正执行检索时，才去加载 Chroma 和 BGE 模型
    from ..rag.vector_store import vector_store
    return vector_store

def search_codebase(query:str, top_k:int=3):

    results = _get_vector_store().search(query, top_k)
    output_parts = []
    for i,result in enumerate(results):
        output_parts.append(
            f"""
        --- 相关片段 {i + 1} ---
        文件路径：{result['file_path']}
        相关度：{1 - result['distance']:.2f}
        内容：
        {result['content']}
                """.strip()
        )
    return "\n\n".join(output_parts)






