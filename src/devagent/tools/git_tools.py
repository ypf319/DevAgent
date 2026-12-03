import subprocess

def git_log(limit: int = 10, repo_path: str = ".") -> str:
    try:
        result = subprocess.run(
            ["git", "-C", repo_path, "log", f"-{limit}",
             "--pretty=format:%h | %an | %ad | %s", "--date=short"],
            capture_output=True, text=True, timeout=20,
        )
    except subprocess.TimeoutExpired:
        return "git log timed out"
    except FileNotFoundError:
        return "git have not been installed yet"

    if result.returncode != 0:
        return f"git log failed : {result.stderr.strip()}"
    if not result.stdout.strip():
        return f"no git commited in this entry(maybe not git repo)"
    return f"{limit} commits recently:\n{result.stdout.strip()}"
