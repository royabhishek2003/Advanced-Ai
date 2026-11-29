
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

response = client.embeddings.create(
    model="nomic-embed-text",
    input=[
        "i am a good boy",
        "python is a good language",
        "Hello Bachhon"
    ]
)


for i, emb in enumerate(response.data):
    
    print (f"{i}th embedding length is:  {len(emb.embedding)} ")
    

