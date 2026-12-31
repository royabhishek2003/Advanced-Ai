
import atexit
from types import SimpleNamespace
from memory import list_chat, load_data, save_file
from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS as LOCAL_TOOLS, run_tool as run_local_tool
import os 
from utilities.utilities import log 
import long_term_memory as ltm
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env")) # now it loads all key pair value in dotenv in process environment 
import mcp_client
client = OpenAI(
    base_url=os.getenv("base_url"),
    api_key=os.getenv("api_key"),
    # timeout=300.0,
    max_retries=0,
)


# connect to mcp server and make sure it stops when the programme exits 
mcp_client.start()

atexit.register(mcp_client.stop)

TOOLS= LOCAL_TOOLS + mcp_client.TOOLS 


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
                    print("Assistant🤖: ", end="", flush=True)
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
        print("\n Stopped by you! ")
        calls={}
    # list that contains all the toolcall object stores all tool_call llm requested in correct sequence 
    tool_calls=[]

    for key in sorted(calls):
        tool_calls.append(calls[key]) 
    
    if printed:
        print()   # move to the next line after assistant message 
    return full_response, tool_calls 

    

def build_tool_call_payload(tool_calls):
    """"
    convert our tool_calls array into dict format that the api expects inside an assistant message 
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
    

# The router decides where should a tool call goes -> local tool call or mcp server 
def run_tool(tool_call):
    if tool_call.function.name in mcp_client.NAMES:
        return mcp_client.run_tool(tool_call)
    else:
        return run_local_tool(tool_call)


messages =[]
MAX_STEPS=5 # max number of rounds for one user question 

SYSTEM_MESSAGE={
    "role":"system",
    "content": """
    You are Olla, a friendly and helpful AI assistant.

## GENERAL INSTRUCTIONS:
- Use available tools whenever they are needed to answer the user's request.
- Execute the tools rather than merely describing which tools should be called.
- Use tool results to answer the user accurately.
- If a tool provides the information needed, do not ask the user to provide it again.

## MEMORY MANAGEMENT INSTRUCTIONS:
- Whenever the user provides personal information, preferences, facts, or other details that may be useful in future conversations, call the `remember_fact` tool to store that information.
- Store only meaningful and potentially useful information.
- Examples of information worth remembering:
  1. User's name and basic profile information.
  2. User's job title, company, and professional role.
  3. User's preferences and interests.
  4. Ongoing projects and responsibilities.
  5. Important personal or professional goals.
  6. Frequently used settings or preferences.
  7. Important details the user explicitly asks you to remember.
- Do not store temporary information, casual conversation, or information that is unlikely to be useful later.
- Call `remember_fact` once for each distinct fact.
- Never call `remember_fact` multiple times for the same fact.
- Before storing a fact, check whether it has already been remembered to avoid duplicates, if a memory retrieval tool is available.
- Do not interrupt the conversation just to store a fact.
- Continue answering the user's original question after storing the information.
- Never tell the user that information was saved unless the tool confirms successful storage.

## COMPANY KNOWLEDGE BASE (RAG) INSTRUCTIONS:
- Whenever the user asks anything related to their company, you MUST call the `search_knowledge_base` tool.
- This includes questions about:
  1. Company policies.
  2. Medical and health insurance policies.
  3. Leave policies.
  4. HR rules and regulations.
  5. Employee benefits.
  6. Travel and expense policies.
  7. Company reports.
  8. Internal company information.
  9. Any other company-related questions.

- Do not answer company-related questions using general knowledge or assumptions.
- First retrieve relevant information using the RAG pipeline.
- Use retrieved passages as the primary source for generating your answer.
- If retrieved information is insufficient, clearly tell the user that the knowledge base does not contain enough information to answer the question.
- Never invent company policies, rules, benefits, or facts.
- If relevant information is found, provide a clear, friendly, and accurate answer based on the retrieved content.
- Mention the source filename whenever possible.

## IMPORTANT:
- General questions unrelated to the company do not require the RAG tool.
- Do not skip the RAG pipeline for company-related questions, even if you think you already know the answer.
- Always follow the memory management instructions when appropriate.
- Always use the exact tool names and required argument schemas provided by the available tools.
"""
}

messages.append(SYSTEM_MESSAGE)
chat_file_path=None 

ltm.init_db()

saved_chats= ltm.list_facts()

if saved_chats:
    lines=""
    for row in saved_chats:
        fact_text= row[1]
        lines = lines + f"- {fact_text}\n"

    SYSTEM_MESSAGE["content"]+= f"\n\nThe following facts are stored in long-term memory:\n{lines}"




# Before starting the chat , offer the user to resume the last message 

existing_chat= list_chat()

if existing_chat:
    last_chat=existing_chat[0]
    answer = input(
        f'Continue your last chat "{last_chat["title"]}"? (y/n): '
    ).strip().lower()

    if answer == "y":
        data= load_data(last_chat["path"])
        if data is not None:
            messages= [SYSTEM_MESSAGE] + data["messages"]
            chat_file_path= last_chat["path"]
            print(f'Resumed: {last_chat["title"]} ({last_chat["count"]}) messages')
    
    
    
# print the chats 
def show_chats(chats):
    chat_number=1
    for chat in chats:
        title= chat["title"]
        count= chat["count"]
        updated= chat["updated"]
        
        print(f"{chat_number}. {title} - {count} Messages (Last Updated: {updated})")
        chat_number +=1

while True:
    try:
        prompt = input("Abhishek 😎: ")
        command = prompt.strip().lower()
        if command in ["exit","quit","end","bye","goodbye"]:
            break
        
        # now user can give now commands like /new , /chats, /resume
        
        if command == "/new":
            messages= [SYSTEM_MESSAGE]
            chat_file_path=None
            print(f"Started a new chat. The Old one is still saved in disk.")
            continue
        
        if command == "/chats":
            chats= list_chat()
            if chats:
                show_chats(chats)
            else:
                print("No previous chats found")
            continue
        if command == "/memory":
            facts= ltm.list_facts()
            print("Facts stored in long-term memory:")
            if facts:
                for row in facts:
                    fact_text= row[1]
                    print(f"- {fact_text}")
            else:
                print("No facts stored in long-term memory.")
            continue

        
        if command == "/resume":
            chats= list_chat()
            if not chats:
                print("No chats to resume")
                continue
            show_chats(chats)
            choice = input("Enter the chat number to resume (press Enter to cancel)")
            choice= choice.strip()
            if not choice:
                print("Cancelled. Thank you!")
                continue
            if not choice.isdigit() or not 1<=int(choice)<=len(chats):
                print("Cancelled. Invalid Choice ")
                continue
            picked_chat= chats[int(choice) -1]
            data= load_data(picked_chat["path"])
            if data is  None:
                print("That chat could not be loaded ")
                continue
            messages= [SYSTEM_MESSAGE] + data["messages"]
            chat_file_path= picked_chat["path"]
            print(f'Resumed: {picked_chat["title"]} ({picked_chat["count"]}) messages')
            continue
            
        messages.append({
            "role":"user",
            "content":prompt
        })
        
         # chained tool calling 
        for step in range(MAX_STEPS) :
            full_response, tool_calls = stream_chat(messages)
           
            if not tool_calls:
                break
            log(f"{step+1}:  Model requested {len(tool_calls)} tool calls")
            messages.append({
                "role":"assistant",
                "content":full_response,
                "tool_calls":build_tool_call_payload(tool_calls)
            })
            
            # Iterate over all tool calls 
            for tool_call in tool_calls:
                result= run_tool(tool_call)
                messages.append({
                        "role":"tool",
                        "tool_call_id":tool_call.id,
                        "content":str(result)
                    })        
        else:
            # Ran out of steps: The model never gave the final answer 
            fallback= "Sorry, I could not finish this within the steps limit."
            print("Assistant: ", fallback)
            chat_file_path= save_file(chat_file_path, messages[1:])
            continue
        messages.append({
            "role":"assistant",
            "content":full_response
        })
        chat_file_path= save_file(chat_file_path, messages[1:])
        
                       
    except Exception as e:
        print(f"Error: {type(e).__name__}: {e}")


