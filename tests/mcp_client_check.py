"""Real stdio connection test: python tests/mcp_client_check.py"""
import asyncio, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
async def main():
    async with stdio_client(StdioServerParameters(command=sys.executable,args=["mcp_server.py"])) as (r,w):
        async with ClientSession(r,w) as s:
            await s.initialize(); print([t.name for t in (await s.list_tools()).tools])
            print((await s.call_tool("get_business_summary",{})).content)
asyncio.run(main())
