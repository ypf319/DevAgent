import asyncio
from devagent.mcp_server.client import list_tools_async, call_tool

if __name__ == "__main__":
    tools = asyncio.run(list_tools_async())
    print("MCP 发现的工具：")
    for t in tools.tools:
        print(f"- {t.name}")

    print("\n调用 read_file：")
    print(call_tool("read_file", {"path": "src/devagent/config.py"})[:120])