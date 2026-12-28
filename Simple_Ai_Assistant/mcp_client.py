import asyncio 
import json 
import os
import sys
from fastmcp import Client
from pathlib import Path
import threading
from utilities.utilities import log 
from fastmcp.client.transports import StdioTransport


SERVER_FILE= str(Path("mcp_servers/utilityServer.py").resolve())

TOOLS=[] # the mcp tools in the format our model understands 
NAMES=set()  # the names of the tools for the router 

# global variables 
_loop= None
_client=None    

# Hand a job to the helper thread and wait for the result
def _run(coroutin):
    return asyncio.run_coroutine_threadsafe(coroutin, _loop).result()


# pull the plain text from the result object
def _result_to_text(result):
    parts=[]
    for item in result.content:
        if item.type == "text":
            parts.append(item.text)
    
    return "\n".join(parts).strip()

# Turn an mcp tool into format our model expects 

def _to_openai_format(tool):
    return {
        "type":"function",
        "function":{
            "name": tool.name,
            "description": tool.description,
            "parameters": tool.input_schema
        }
    }

# connect to the mcp server and return a client object
async def _connect():
    transport= StdioTransport(command= sys.executable, args=[SERVER_FILE], keep_alive=False)
    client= Client(transport=transport)
    await client.__aenter__()    # open the connection and leave it open 
    return client 


# start a helper thread that connects to the mcp server and discover its tools 
def start():
    global _loop, _client
    _loop= asyncio.new_event_loop()
    threading.Thread(target= _loop.run_forever, daemon=True).start()

    _client= asyncio.run(_connect())

    for tool in asyncio.run(_client.list_tools()):
        TOOLS.append(_to_openai_format(tool))
        NAMES.add(tool.name)


# Run one of the tools on the mcp server and return the result

def run_tool(tool_call):
    name = tool_call.function.name

    try:
        arguments= json.loads(tool_call.function.arguments or "{}")
        log(f"{name}({arguments}) [via MCP]")
        result= asyncio.run(_client.call_tool(name, arguments))
        text= _result_to_text(result)
        if text.is_error:
            log(f"Error from {name}: {text}")
            text= f"Error while running {name}: {text}"

    except Exception as e:
        log(f"Error while running {name}: {e}")
        text= f"Error while running {name}: {e}"

    log(f" ->{text}")
    return text



# Stop the helper thread and close the connection to the mcp server
def stop():
    global _loop, _client
    if _client is not None:
        try:
            _run(_client.__aexit__(None, None, None))
        except Exception as e:
            log(f"Error while closing MCP client: {e}")
        _client = None

    if _loop is not None:
        _loop.call_soon_threadsafe(_loop.stop)
        _loop = None








