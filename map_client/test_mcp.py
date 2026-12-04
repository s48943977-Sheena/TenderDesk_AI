
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    params = StdioServerParameters(
        command="/usr/local/bin/python3",
        args=["/Users/ruhifarhaz/Desktop/TenderDesk_AI/mcp_server.py"]
    )

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            result = await session.call_tool(
                "change_tender_status",
                {"tender_id": "TND005", "status": "New"}
            )

            for item in result.content:
                print(item.text)


asyncio.run(main())
