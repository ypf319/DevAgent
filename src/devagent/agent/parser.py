import re

ANSWER_RE = re.compile(r"###\s*回答(.*?)(?=###\s*信息来源|$)", re.S)
SOURCE_RE = re.compile(r"###\s*信息来源(.*)", re.S)
PATH_RE = re.compile(r"[\w/.-]+\.(?:py|md|toml|json|yaml|yml|js|ts|html|css)")


def parse_answer(content: str) -> dict:
    answer_match = ANSWER_RE.search(content)
    source_match = SOURCE_RE.search(content)

    answer = answer_match.group(1).strip() if answer_match else content.strip()
    source_block = source_match.group(1).strip() if source_match else ""
    sources = PATH_RE.findall(source_block)

    return {"answer": answer, "source_block": source_block, "sources": sources}

def validate_sources(parsed: dict, allowed_path: set[str]) -> dict:
    problems: list[str] = []

    if not parsed["sources"]:
        problems.append("缺少性息来源路径")

    unknown = [s for s in parsed["sources"] if allowed_path and s not in allowed_path]
    if unknown:
        problems.append(f"来源路径不在本次检索结果中：{unknown}")

    return {"ok": len(problems) == 0, "problems": problems}


def collect_allowed_paths(messages: list[dict]) -> set[str]:
    allowed: set[str] = set()
    messages = messages[::-1]
    for index, message in enumerate(messages):
        if message["role"] == "user":
            messages = messages[:index]
            break

    for message in messages:
        content = message["content"]
        if isinstance(content, str) and "文件路径：" in content:
            for line in content.splitlines():
                if "文件路径：" in line:
                    allowed.add(line.split("文件路径：", 1)[1].strip())
    return allowed



