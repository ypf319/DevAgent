import os
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
from .reranker import rerank
import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

class VectorStore:
    def __init__(self, persist_dir:str = "./data/vector_db", collection_name:str="code_knowledge"):

        os.makedirs(persist_dir, exist_ok=True)

        self.client = chromadb.PersistentClient(path = persist_dir)#客户

        self.embedding = SentenceTransformerEmbeddingFunction(
            model_name="BAAI/bge-small-zh-v1.5"
        )

        self.collection = self.client.get_or_create_collection(
            name = collection_name,
            embedding_function = self.embedding,
            metadata={"description":"代码仓库知识库"}#元数据
        )

    def add_document(self,chunks:list[dict[str, str]]):

        ids = []
        documents = []
        metadatas = []
        for chunk in chunks:
            chunk_id = f"{chunk["file_path"]}#chunk_{chunk['chunk_index']}"
            ids.append(chunk_id)
            documents.append(chunk["content"])
            metadatas.append(
                {
                    "file_path": chunk["file_path"],
                    "chunk_index": chunk["chunk_index"],
                }
            )

        self.collection.upsert(
            ids = ids,
            documents = documents,
            metadatas = metadatas,
        )

        print(f"[向量库] 已存入 {len(ids)} 个文本块")

    def search(self,query:str, top_k:int=4):
        results = self.collection.query(
            query_texts=[query],
            n_results=max(top_k*5, 20),
        )

        docs = []
        for i in range(len(results["documents"][0])):
            docs.append({
                "file_path": results["metadatas"][0][i]["file_path"],
                "content": results["documents"][0][i],
                "distance": results["distances"][0][i],
            })

        try:
            from .reranker import rerank
            docs = rerank(query, docs, top_k)
        except Exception as e:
            print(f"[RAG] 重排不可用，回退向量排序：{e}")
            docs = docs[:top_k]

        return docs

vector_store = VectorStore()




