
from types import SimpleNamespace

from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS, run_tool
import os 
from utilities.utilities import log 
load_dotenv() # now it loads all key pair value in dotenv in process environment 

client = OpenAI(
    base_url=os.getenv("base_url"),
    api_key=os.getenv("api_key"),
    # timeout=300.0,
    max_retries=0,
)

def stream_chat(history):
    stream = client.chat.completions.create(
        model=os.getenv("model"),
        messages=history,
        tools=TOOLS,
        stream=True
    )
    full_response="" 
    calls={}
    printed=False
    try:
        for chunk in stream:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta
            # Content Streaming 
            if delta.content:
                if not printed:
                    printed=True
                    print("Assistnt🤖: ", end="", flush=True)
                piece = delta.content
                if piece:
                    print(piece, end="", flush=True)
                    full_response+=piece   # i will send it to llm for full history
            # storing tool calls object  of chunks into list
            for tc in (delta.tool_calls or []):
                obj= calls.setdefault(
                    tc.index,
                    SimpleNamespace(id=None, function = SimpleNamespace(
                        name="",
                        arguments=""
                    ))
                )
                if tc.id:
                    obj.id= tc.id
                if tc.function and tc.function.name:
                    obj.function.name += tc.function.name
                if tc.function and tc.function.arguments:
                    obj.function.arguments += tc.function.arguments
    except KeyboardInterrupt:
        print("\n Stoped by you! ")
        calls={}
    # list that contains all the toolcall object stores all tool_call llm requested in correct sequence 
    tool_calls=[]

    for key in sorted(calls):
        tool_calls.append(calls[key]) 
    
    if printed:
        print()   # move to the next line after assiatnt message 
    return full_response, tool_calls 

    

def build_tool_call_payload(tool_calls):
    """"
    covert our tool_calls array into dict format that the api expects inside an assiatnt message 
    """
    payload=[]
    for tool_call in tool_calls:
        tool_call_dict={
            "id":tool_call.id,
            "type":"function",
            "function":{
                "name":tool_call.function.name,
                "arguments":tool_call.function.arguments
            }
        }
        payload.append(tool_call_dict)
    
    return payload
    

message =[]
MAX_STEPS=5 # max number of rounds for one user question 
message.append({
    "role":"system",
    "content": """
    You are Olla, a friendly and helpful AI assistant.

    GENERAL INSTRUCTIONS:
    - Use available tools whenever they are needed to answer
      the user's request.
    - Execute the tools rather than merely describing which
      tools should be called.
    - Use tool results to answer the user accurately.
    - If a tool provides the information needed, do not ask
      the user to provide it again.

    COMPANY KNOWLEDGE BASE (RAG) INSTRUCTIONS:
    - Whenever the user asks anything related to their company,
      you MUST call the search_knowledge_base tool.
    - This includes questions about:
        1. Company policies
        2. Medical and health insurance policies
        3. Leave policies
        4. HR rules and regulations
        5. Employee benefits
        6. Travel and expense policies
        7. Company reports
        8. Internal company information
        9. Any other company-related questions.

    - Do not answer company-related questions using your
      general knowledge or assumptions.
    - First retrieve relevant information using the RAG pipeline.
    - Use the retrieved passages as the primary source for
      generating your answer.
    - If the retrieved information is insufficient, clearly
      tell the user that the knowledge base does not contain
      enough information to answer their question.
    - Never invent company policies, rules, benefits, or facts.
    - If relevant information is found, provide a clear,
      friendly, and accurate answer based on the retrieved content.
    - Mention the source filename whenever possible.

    IMPORTANT:
    - General questions that are unrelated to the company
      do not require the RAG tool.
    - Do not skip the RAG pipeline for company-related questions,
      even if you think you already know the answer.

    """
})


while True:
    try:
        prompt = input("Abhishek 😎: ")
        if prompt.lower() in ["exit","quit","end","bye","goodbye"]:
            break
        message.append({
            "role":"user",
            "content":prompt
        })
        
         # chained tool calling 
        for step in range(MAX_STEPS) :
            full_response, tool_calls = stream_chat(message)
           
            if not tool_calls:
                break
            log(f"{step+1}:  Model requested {len(tool_calls)} tool calls")
            message.append({
                "role":"assistant",
                "content":full_response,
                "tool_calls":build_tool_call_payload(tool_calls)
            })
            
            # Iterate over all tool calls 
            for tool_call in tool_calls:
                result= run_tool(tool_call)
                message.append({
                        "role":"tool",
                        "tool_call_id":tool_call.id,
                        "content":str(result)
                    })        
        else:
            # Ran out of steps: The model never gave the final answer 
            fallback= "soory , i could not finish this within steps limit."
            print("Assistant: ", fallback)
            continue
        message.append({
            "role":"Assistant",
            "content":full_response
        })
        
                       
    except Exception as e:
        print(f"Error: {type(e).__name__}: {e}")


