
from types import SimpleNamespace

from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS, run_tool
import os

from utilities.utilities import log

load_dotenv()

client = OpenAI(
    base_url=os.getenv("base_url"),
    api_key=os.getenv("api_key"),
    timeout=300.0,
    max_retries=0,
)

stream = client.chat.completions.create(
    model=os.getenv("model"),
    messages=[
        {
            "role": "user",
            "content": "What is the current weather in Seattle city ?"
        }
    ],
    tools=TOOLS,
    stream=True,  # Enable streaming explicitly
)
calls={}

for chunk in stream:
    if not chunk.choices:
        continue

    delta = chunk.choices[0].delta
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

# list that contains all the toolcall object stores all tool_call llm requested in correct sequence 
calls_list=[]

for key in sorted(calls):
    calls_list.append(calls[key])

print(calls_list)
    

