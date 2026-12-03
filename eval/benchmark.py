import json
from pathlib import Path

from devagent.agent.multi_agent_graph import multi_agent
from devagent.llm_client import llm_client

def load_dataset(path:str = "eval/dataset.json") -> list[dict]:
    return json.loads(Path(path).read_text(encoding="utf-8"))

def judge(question: str, answer: str, expected:dict) -> dict:
    messages = [{
        "role": "user",
        "content": (
            "你是严格的代码评审。\n"
            f"问题：{question}\n回答：{answer}\n"
            f"期望命中文件：{expected['expected_files']}\n"
            "只输出 JSON，字段："
            '{"relevance": 1到5的整数, "source_hit": true或false, '
            '"hallucination": true或false, "comment": "一句话点评"}'
        ),
    }]

    resp = llm_client.chat(messages,None)
    return json.loads(resp["choices"][0]["message"]["content"])


def run():
    dataset = load_dataset("eval/dataset.json")
    report = []

    for item in dataset:
        answer = multi_agent.run_with_session(item["question"], "eval")
        result = judge(item["question"], answer, item)
        report.append({"id": item["id"], **result})

    avg_rel = sum(r["relevance"] for r in report) / len(report)
    hit = sum(r["source_hit"] for r in report) / len(report)
    halluc = sum(r["hallucination"] for r in report)

    print("===== 评测报告 =====")
    print(f"样本数：{len(report)}")
    print(f"平均相关性：{avg_rel:.2f} / 5")
    print(f"出处命中率：{hit:.0%}")
    print(f"疑似编造条数：{halluc}")

    for r in report:
        print(f"- [{r['id']}] 相关性 {r['relevance']} | 命中 {r['source_hit']} | {r['comment']}")

    return report

if __name__ == '__main__':
    run()