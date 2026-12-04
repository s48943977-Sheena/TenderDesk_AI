
import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


SERVER_PATH = Path(__file__).resolve().parent.parent / "mcp_server.py"


async def _call_mcp_tool_async(tool_name, arguments):
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_PATH)]
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            result = await session.call_tool(
                tool_name,
                arguments
            )

            if result.isError:
                raise RuntimeError(
                    f"MCP tool error: {tool_name}"
                )

            text_parts = [
                item.text
                for item in result.content
                if hasattr(item, "text")
            ]

            if not text_parts:
                return None

            if len(text_parts) == 1:
                try:
                    return json.loads(text_parts[0])
                except json.JSONDecodeError:
                    return text_parts[0]

            parsed_results = []
            for item in text_parts:
                try:
                    parsed_results.append(json.loads(item))
                except json.JSONDecodeError:
                    parsed_results.append(item)

            return parsed_results


def call_mcp_tool(tool_name, arguments=None):
    return asyncio.run(
        _call_mcp_tool_async(
            tool_name,
            arguments or {}
        )
    )


def search_tenders():
    return call_mcp_tool("search_tenders")


def get_tender_details(tender_id):
    return call_mcp_tool(
        "get_tender_details",
        {"tender_id": tender_id}
    )


def get_business_information():
    return call_mcp_tool("get_business_information")


def check_tender_status(tender_id):
    return call_mcp_tool(
        "check_tender_status",
        {"tender_id": tender_id}
    )


def change_tender_status(tender_id, status):
    return call_mcp_tool(
        "change_tender_status",
        {
            "tender_id": tender_id,
            "status": status
        }
    )


def get_tender_risk(tender_id):
    return call_mcp_tool(
        "get_tender_risk",
        {"tender_id": tender_id}
    )
