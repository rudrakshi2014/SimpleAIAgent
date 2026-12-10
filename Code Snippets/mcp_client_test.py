from fastmcp import Client
import asyncio
from pathlib import Path

# MCP_SERVER = "mcp_servers/weather_server.py"
# SAMPLE_INPUTS = {"get_city_weather": {"city": "Delhi"}}

MCP_SERVER = "mcp_servers/knowledgeBase/server.py"
SAMPLE_INPUTS = {"search_knowledge_base": {"query": "What is the maternityleave policy for employees?"}}

def result_to_text(result):
    parts = []
    for item in result.content:
        if item.type == "text":
            parts.append(item.text)

    return "\n".join(parts).strip()
   
    
async def main():
    async with Client(Path(MCP_SERVER)) as client:
        tools = await client.list_tools()  # List all available tools on the MCP server
        print(f"No. of available Tools on {MCP_SERVER}: {len(tools)}")
        for tool in tools:
            print(f"Tool Name       : {tool.name}")
            print(f"Tool Description: {tool.description}")
            print(f"Tool Inputs     : {tool.input_schema}")

            result = await client.call_tool(tool.name, SAMPLE_INPUTS.get(tool.name, {}))
            print(f"Tool Result     : {result_to_text(result)}\n")

asyncio.run(main())
