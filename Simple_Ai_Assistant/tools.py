from datetime import datetime
import requests 
import json 
from utilities.utilities import log 
from rag import search
def get_current_time():
    return datetime.now().strftime("%d/%m/%Y, %H:%M:%S")

def get_city_weather(city):
    url= f"https://wttr.in/{city}?format=3"
    result = requests.get(url, timeout=10)
    result.raise_for_status()
    return result.text
    
    
def get_user_city():
    return "Bangalore"

def search_knowledge_base(query: str):

    result = search(query, top_k=2)

    print(f"Knowledge Base Search: {query}")

    for r in result:
        print(
            f"{r['score']:.2f} - {r['filename']} #{r['chunkid']}"
        )

    blocks = []

    for r in result:
        sourceFileName = r["filename"]
        chunk_id = r["chunkid"]
        chunk_text = r["text"]

        header = f"[{sourceFileName} #{chunk_id}]"
        block = f"{header}\n{chunk_text}"

        blocks.append(block)

    return "\n\n".join(blocks)

    
    

# Tools =[{},{}...]

TOOLS = [
    {
        "type":"function",
        "function":{
            "name":"get_current_time",
            "description":"Returns the current date and time as a formatted string",
            "parameters":{
                "type":"object",
                "properties":{}
            }
        }
    },{
        "type":"function",
        "function":{
            "name":"get_city_weather",
            "description":"Returns the current weather of a given city ",
            "parameters":{
                "type":"object",
                "properties":{
                      "city":{
                          "type":"string",
                          "description":"city to get the weather for."
                      }
                },
                "required":["city"]
            }
        }
    },{
    "type": "function",
    "function": {
        "name": "get_user_city",
        "description": (
            "Returns the user's configured home city. "
            "Call this function whenever the user asks about "
            "their city, home city, or local weather without "
            "specifying a city. Takes no arguments. "
            "Do not ask the user for their city first."
        ),
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    }
   },
{
  "type": "function",
  "function": {
    "name": "search_knowledge_base",
    "description": "Searches the Zorvex Technologies company knowledge base, including leave, medical, HR, reports, and travel expense policies. Use this tool whenever the user asks a question about company policies or internal company information. Returns the most relevant passages along with their source filenames.",
    "parameters": {
      "type": "object",
      "properties": {
        "query": {
          "type": "string",
          "description": "The user's question, rewritten as a short, self-contained search query. Preserve the original meaning and include the important keywords needed to find relevant information."
        }
      },
      "required": ["query"]
    }
  }
}

]

FUNCTIONNAME_TO_FUNCTIONMAP={
    "get_current_time":get_current_time,
    "get_city_weather":get_city_weather,
    "get_user_city":get_user_city,
    "search_knowledge_base":search_knowledge_base
}


def run_tool(tool_call):
    fn_name=tool_call.function.name
    fn_args=json.loads(tool_call.function.arguments or "{}")
                
    fn = FUNCTIONNAME_TO_FUNCTIONMAP.get(fn_name)
    if fn is None:
        return f"Error: Unknown tool '{fn_name}'"
        
    try:
        log(f"{fn_name}({fn_args})")
        result = fn(**fn_args)
        log(f"     ->{result}")
    except Exception as e:
        result = f"Tool error: {type(e).__name__}: {e}"
        
    return result




