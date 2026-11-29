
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
            "content": "Explain what an API is in 100 words"
        }
    ],
    tools=TOOLS,
    stream=True,  # Enable streaming explicitly
)

full_response=""
for chunk in stream:
    if not chunk.choices:
        continue

    piece = chunk.choices[0].delta.content

    if piece:
        print(piece, end="", flush=True)
        full_response+=piece   # i will send it to llm for full history 

print()
