import sys
import subprocess

MAX_OUTPUT = 2000

def run_tests(test_path: str = "tests", timeout: int = 60) -> str:
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pytest", test_path, "-q"],
        capture_output = True, text = True, timeout = timeout,
        )
    except subprocess.TimeoutExpired:
        return f"测试执行超时（{timeout} 秒）"

    output = (result.stdout + result.stderr).strip()
    if "No module named pytest" in output:
        return "未安装 pytest，请执行：pip install pytest"
    if len(output) > MAX_OUTPUT:
        output = output[:MAX_OUTPUT] + "\n... [输出过长，已截断]"

    if result.returncode == 0:
        return f"✅ 测试通过\n\n{output}"
    return f"❌ 测试未通过（退出码 {result.returncode}）\n\n{output}"