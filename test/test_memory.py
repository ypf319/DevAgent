from devagent.rag.memory_store import add_memory, search_memory
from devagent.agent.memory import recall_memory, extract_memory

if __name__ == "__main__":
    # 1. 写入一条偏好
    add_memory("用户习惯用中文提问，回答要简洁分点。", {"type": "preference"})

    # 2. 新问题开场召回
    block = recall_memory("我喜欢什么样的回答风格？")
    print("召回结果：\n", block)

    # 3. 提炼演示
    extract_memory("这个项目的向量库用什么？", "用 Chroma + BGE-small-zh 嵌入。")
    print("\n二次召回：\n", recall_memory("向量库选型"))