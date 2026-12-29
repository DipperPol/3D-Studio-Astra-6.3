"""Run inside the connector venv. Only the two named read-only tools are called."""

import asyncio
import json
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def query(session, name, args):
    response = await session.call_tool(name, args)
    if response.isError:
        raise ValueError(response.content[0].text)
    payload = json.loads(response.content[0].text)
    if payload.get("status") != "ok":
        raise ValueError(payload.get("message", "Blender did not confirm the read."))
    return payload.get("result", payload)


async def main(port, action, object_name=None):
    params = StdioServerParameters(
        command=sys.executable,
        args=["-IB", "-m", "blmcp"],
        env={"BLENDER_MCP_HOST": "127.0.0.1", "BLENDER_MCP_PORT": port},
    )
    async with stdio_client(params) as (reader, writer), ClientSession(reader, writer) as session:
        server = await session.initialize()
        tools = {item.name for item in (await session.list_tools()).tools}
        if not {"get_objects_summary", "get_object_detail_summary"} <= tools:
            raise ValueError("This MCP server does not offer both inspection tools.")
        if action == "doctor":
            return print(
                f"{server.serverInfo.name} · {len(tools)} tools · no Blender connection requested"
            )
        if action == "inspect" and object_name is not None:
            detail = await query(session, "get_object_detail_summary", {"name": object_name})
            return print(json.dumps(detail, ensure_ascii=False, indent=2))
        summary = await query(session, "get_objects_summary", {})
        if action == "inspect":
            return print(json.dumps(summary, ensure_ascii=False, indent=2))
        cube = await query(session, "get_object_detail_summary", {"name": "Cube"})
        if summary["scene_name"] != "Scene" or cube["dimensions"] != [2.0, 2.0, 2.0]:
            raise ValueError("Unexpected factory scene or cube dimensions.")
        print("Blender Lab MCP · factory scene and 2 × 2 × 2 cube confirmed without rendering.")


if __name__ == "__main__":
    try:
        asyncio.run(main(*sys.argv[1:]))
    except Exception as error:
        while isinstance(error, ExceptionGroup):
            error = error.exceptions[0]
        sys.exit(f"MCP inspection failed · {error}")
