from ..llm_client import llm_client
from ..rag.memory_store import add_memory, search_memory

def extract_memory(question:str, answer:str):
    messages = [{
        "role": "user",
        "content": (
            "判断下面对话里有没有值得长期记住的事实（项目结论、用户偏好、固定约定）。"
            "有则用一句话输出记忆内容；没有则只输出 NONE。\n"
            f"问题：{question}\n回答：{answer}"
    ),
    }]
    try:
        resp = llm_client.chat(messages, None)
        content = resp["choices"][0]["message"]["content"].strip()
    except Exception:
        return

    if content and content != "NONE":
        add_memory(content, {"type": "fact"})

def recall_memory(query:str, top_k:int=3):
    memories = search_memory(query, top_k)
    if not memories:
        return ""
    lines = [f"- {m['text']}" for m in memories]
    return "【历史长期记忆】\n" + "\n".join(lines)

