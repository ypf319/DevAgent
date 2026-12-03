import os
from ..exceptions import DevAgentBaseError


def read_file(path):
    if not os.path.exists(path):
        raise DevAgentBaseError("File not found: {}".format(path))

    if not os.path.isfile(path):
        raise DevAgentBaseError("its not file: {}".format(path))

    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        return content
    except Exception as e:
        raise DevAgentBaseError("文件读取失败: {}".format(e))


def file_list(dir_path: str = ".", max_depth: int = 2):
    if not os.path.exists(dir_path):
        raise DevAgentBaseError("目录不存在: {}".format(dir_path))
    if not os.path.isdir(dir_path):
        raise DevAgentBaseError("不是目录: {}".format(dir_path))

    lines = ["{}/".format(dir_path)]
    ignore = {
        ".git", ".venv", "__pycache__", ".idea", ".vscode",
        ".DS_Store", "node_modules", "dist", "build", "data"
    }

    def _walk(cur, depth, prefix):
        if depth > max_depth:
            return
        try:
            entries = sorted(os.listdir(cur))
        except PermissionError:
            lines.append(prefix + "【无权限】")
            return

        entries = [
            e for e in entries
            if e not in ignore and not e.startswith(".env")
        ]

        for i, entry in enumerate(entries):
            full_path = os.path.join(cur, entry)
            is_last = (len(entries) - 1 == i)
            is_dir = os.path.isdir(full_path)
            suffix = "/" if is_dir else ""
            lines.append(prefix + ("└── " if is_last else "├── ") + entry + suffix)
            if is_dir:
                _walk(full_path, depth + 1, prefix + ("    " if is_last else "│   "))

    _walk(dir_path, 1, "    ")

    return "\n".join(lines)
