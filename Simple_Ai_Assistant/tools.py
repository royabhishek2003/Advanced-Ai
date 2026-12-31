from datetime import datetime
import requests 
import json 
from utilities.utilities import log 
from rag import search
import long_term_memory as ltm 


def get_city_weather(city):
    url= f"https://wttr.in/{city}?format=3"
    result = requests.get(url, timeout=10)
    result.raise_for_status()
    return result.text
   
    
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


def remember_fact(fact):
    ltm.add_fact(fact)
    return f"Fact remembered: {fact}"
   

# Tools =[{},{}...]

TOOLS = [
    {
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
,{

  "type": "function",
  "function": {
    "name": "remember_fact",
    "description": "Stores a fact in long-term memory for future reference. Use this tool when the user provides information that should be remembered for later.",
    "parameters": {
      "type": "object",
      "properties": {
        "fact": {
          "type": "string",
          "description": "The fact to be stored in long-term memory."
        }
      },
      "required": ["fact"]
    }
  }
}

]

FUNCTIONNAME_TO_FUNCTIONMAP={
    "get_city_weather":get_city_weather,
    "search_knowledge_base":search_knowledge_base,
    "remember_fact":remember_fact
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




