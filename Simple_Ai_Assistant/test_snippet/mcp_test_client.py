import asyncio
from fastmcp import Client
from pathlib import Path

Server_Path= "mcp_servers/utilityServer.py"
Weather_Server_Path= "mcp_servers/weatherServer.py"
Knowledge_Base_Server= "mcp_servers/KnowledgeBase/KnowledgeBaseServer.py"


def result_to_text(result):
    parts=[]
    for item in result.content:
        if item.type == "text":
            parts.append(item.text)
    
    return "\n".join(parts).strip()


async def main():
    print("Server path:", Knowledge_Base_Server)
    print("File exists:", Path(Knowledge_Base_Server).exists())
    async with Client(Path(Knowledge_Base_Server)) as client:
        tools= await client.list_tools()
        print(f"{Knowledge_Base_Server} has {len(tools)} tools")
        for tool in tools:
            print("tool name " ,tool.name)
            print("tool Description ", tool.description)
            print("tool input ",tool.input_schema)

            result= await client.call_tool(tool.name,{"query":"After approval what happened in zorvex technology"})
            print("Result:   ", result_to_text(result))
            print()
            
            


async def main2():
    async with Client(Path(Weather_Server_Path)) as client:
        tools= await client.list_tools()
        print(f"{Weather_Server_Path} has {len(tools)} tools")
        for tool in tools:
            print("tool name " ,tool.name)
            print("tool Description ", tool.description)
            print("tool input ",tool.input_schema)

            result= await client.call_tool(tool.name, {"city":"Delhi"})
            print("Result:   ", result_to_text(result))
            print()
        
        
        
asyncio.run(main())
            
        