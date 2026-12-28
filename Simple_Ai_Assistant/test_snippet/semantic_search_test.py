
import numpy
from openai import OpenAI
from dotenv import load_dotenv
import os 
load_dotenv() # now it loads all key pair value in dotenv in process environment 

client = OpenAI(
    base_url=os.getenv("base_url"),
    api_key=os.getenv("api_key"),
    # timeout=300.0,
    max_retries=0,
)

def get_embedding(text):
    response = client.embeddings.create(
    model="nomic-embed-text",
    input=text
    )
    return response.data[0].embedding

    
def cosine_similarity(A,B):
    dot_prod= numpy.dot(A,B)
    norm_a= numpy.linalg.norm(A)
    norm_b= numpy.linalg.norm(B)
    
    return dot_prod/(norm_a*norm_b)

text1="Python is a programming language "
text2="Python is a very easy and good programming language "
text3="I love to Eat Apple Every morning"


embedding1= get_embedding(text1)
embedding2= get_embedding(text2)
embedding3= get_embedding(text3)

similarity1= cosine_similarity(embedding1, embedding2)
similarity2= cosine_similarity(embedding2, embedding3)
similarity3= cosine_similarity(embedding3, embedding1)

print("Similarity between text1 and text2 is ", similarity1)
print("Similarity between text2 and text3 is ", similarity2)
print("Similarity between text1 and text3 is ", similarity3)




    
    
    
    
