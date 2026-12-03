from devagent.tools.file_tools import file_list
from devagent.tools.git_tools import git_log
from devagent.tools.exec_tools import run_tests


def test_new_tools():
    print("=== list_files ===")
    print(file_list(".", max_depth=2))

    print("\n=== git_log ===")
    print(git_log(limit=5))

    print("\n=== run_tests ===")
    print(run_tests("test", timeout=30))


def test_agent_picks_new_tools():
    from devagent.agent.graph_agent import graph_agent

    print("\n=== Agent 自主调用工具 ===")
    print("Q: 这个项目的目录结构是什么样的？")
    print(graph_agent.run("这个项目的目录结构是什么样的？"))


if __name__ == "__main__":
    test_new_tools()
    test_agent_picks_new_tools()