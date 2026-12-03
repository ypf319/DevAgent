import asyncio
from mcp import ClientSession
from mcp.client.stdio import stdio_client,StdioServerParameters

async def _call_tool_async(tool_name: str, arguments: dict) -> str:
    parameters = StdioServerParameters(
        args = ["-m","devagent.mcp_server.server"],
        command="python"
    )

    async with stdio_client(parameters) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool(tool_name, arguments)
            text = [getattr(c, "text", str(c)) for c in result.content]

            return "\n".join(text)


def call_tool(tool_name: str, arguments: dict) ->str:
    return asyncio.run(_call_tool_async(tool_name, arguments))

async def list_tools_async():
    parameters = StdioServerParameters(
        args = ["-m","devagent.mcp_server.server"],
        command="python"
    )
    async with stdio_client(parameters) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            return await session.list_tools()

