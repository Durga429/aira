import asyncio
from mcp.server import Server, NotificationOptions
from mcp.server.stdio import stdio_server
import mcp.types as types
from pydantic import BaseModel, Field

import sys
import os

# Add parent directory to path so we can import tools (or just import if running from root)
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from mcp_server import tools as mcp_tools

app = Server("airflow-guardian")

@app.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="get_task_status",
            description="Returns the current status of an Airflow task",
            inputSchema={
                "type": "object",
                "properties": {
                    "dag_id": {"type": "string"},
                    "task_id": {"type": "string"},
                    "run_id": {"type": "string"}
                },
                "required": ["dag_id", "task_id", "run_id"]
            }
        ),
        types.Tool(
            name="get_task_logs",
            description="Returns the recent logs for a failed task. Requires the current DEMO_SCENARIO.",
            inputSchema={
                "type": "object",
                "properties": {
                    "dag_id": {"type": "string"},
                    "task_id": {"type": "string"},
                    "run_id": {"type": "string"},
                    "scenario": {"type": "string", "description": "NORMAL, API_FAILURE, or VOLUME_SPIKE"}
                },
                "required": ["dag_id", "task_id", "run_id", "scenario"]
            }
        ),
        types.Tool(
            name="get_task_runtime",
            description="Returns the runtime in seconds of the specific task run",
            inputSchema={
                "type": "object",
                "properties": {
                    "dag_id": {"type": "string"},
                    "task_id": {"type": "string"},
                    "run_id": {"type": "string"}
                },
                "required": ["dag_id", "task_id", "run_id"]
            }
        ),
        types.Tool(
            name="get_historical_runtime",
            description="Returns the historical average runtime in seconds for a task",
            inputSchema={
                "type": "object",
                "properties": {
                    "dag_id": {"type": "string"},
                    "task_id": {"type": "string"}
                },
                "required": ["dag_id", "task_id"]
            }
        ),
        types.Tool(
            name="get_current_data_volume",
            description="Returns the volume of data processed in the current run (in records)",
            inputSchema={
                "type": "object",
                "properties": {
                    "dag_id": {"type": "string"},
                    "task_id": {"type": "string"},
                    "run_id": {"type": "string"},
                    "scenario": {"type": "string"}
                },
                "required": ["dag_id", "task_id", "run_id", "scenario"]
            }
        ),
        types.Tool(
            name="get_historical_data_volume",
            description="Returns the historical average data volume for a task",
            inputSchema={
                "type": "object",
                "properties": {
                    "dag_id": {"type": "string"},
                    "task_id": {"type": "string"}
                },
                "required": ["dag_id", "task_id"]
            }
        ),
        types.Tool(
            name="retry_task",
            description="Triggers a retry of a failed task",
            inputSchema={
                "type": "object",
                "properties": {
                    "dag_id": {"type": "string"},
                    "task_id": {"type": "string"},
                    "run_id": {"type": "string"}
                },
                "required": ["dag_id", "task_id", "run_id"]
            }
        ),
        types.Tool(
            name="switch_execution_profile",
            description="Switches the execution profile (e.g., HIGH_VOLUME_PROFILE)",
            inputSchema={
                "type": "object",
                "properties": {
                    "profile_name": {"type": "string"}
                },
                "required": ["profile_name"]
            }
        )
    ]

@app.call_tool()
async def handle_call_tool(
    name: str, arguments: dict | None
) -> list[types.TextContent]:
    args = arguments or {}
    
    if name == "get_task_status":
        res = mcp_tools.get_task_status(**args)
        return [types.TextContent(type="text", text=str(res))]
    elif name == "get_task_logs":
        res = mcp_tools.get_task_logs(**args)
        return [types.TextContent(type="text", text=str(res))]
    elif name == "get_task_runtime":
        res = mcp_tools.get_task_runtime(**args)
        return [types.TextContent(type="text", text=str(res))]
    elif name == "get_historical_runtime":
        res = mcp_tools.get_historical_runtime(**args)
        return [types.TextContent(type="text", text=str(res))]
    elif name == "get_current_data_volume":
        res = mcp_tools.get_current_data_volume(**args)
        return [types.TextContent(type="text", text=str(res))]
    elif name == "get_historical_data_volume":
        res = mcp_tools.get_historical_data_volume(**args)
        return [types.TextContent(type="text", text=str(res))]
    elif name == "retry_task":
        res = mcp_tools.retry_task(**args)
        return [types.TextContent(type="text", text=str(res))]
    elif name == "switch_execution_profile":
        res = mcp_tools.switch_execution_profile(**args)
        return [types.TextContent(type="text", text=str(res))]
    else:
        raise ValueError(f"Unknown tool: {name}")

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )

if __name__ == "__main__":
    asyncio.run(main())
