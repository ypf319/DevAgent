from mcp.server.mcpserver import MCPServer
from ..tools.file_tools import *
from ..tools.exec_tools import *
from ..tools.git_tools import *
from ..tools.rag_tools import *

mcp = MCPServer("devagent-tools")

@mcp.tool(name="read_file")
def read_file_tool(path: str) -> str:
    """读取指定路径的文本文件内容"""
    return read_file(path)

@mcp.tool(name="file_list")
def list_files_tool(dir_path: str) -> str:
    """列出目录结构，深度默认 2 层"""
    return file_list(dir_path)


@mcp.tool(name="search_codebase")
def search_codebase_tool(query: str, top_k: int = 3) -> str:
    """在代码仓库中语义搜索相关片段"""
    return search_codebase(query, top_k)


@mcp.tool(name="git_log")
def git_log_tool(limit: int = 10, repo_path: str = ".") -> str:
    """查看最近提交记录"""
    return git_log(limit, repo_path)


@mcp.tool(name="run_tests")
def run_tests_tool(test_path: str = "test", timeout: int = 60) -> str:
    """运行 pytest 测试，输出截断 2000 字符"""
    return run_tests(test_path, timeout)


if __name__ == "__main__":
    mcp.run(transport="stdio")