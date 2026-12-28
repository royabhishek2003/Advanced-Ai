
import numpy
from openai import OpenAI
from dotenv import load_dotenv
import os 
load_dotenv() # now it loads all key pair value in dotenv in process environment
from semantic_search_test import get_embedding, cosine_similarity

client = OpenAI(
    base_url=os.getenv("base_url"),
    api_key=os.getenv("api_key"),
    # timeout=300.0,
    max_retries=0,
)

EMBED_MODEL= os.getenv("EMBED_MODEL")
KB_FOLDER= os.getenv("KB_FOLDER")


# Load the documents 
def load_documents(folder= KB_FOLDER):
    documents=[]
    for filename in sorted(os.listdir(KB_FOLDER)):
        if not filename.endswith(".txt"):
            continue
        path= os.path.join(folder,filename)
        with open(path, "r",  encoding='utf-8') as f:
            documents.append({
                "source":filename,
                "text":f.read()
            })
        
    return documents

# Add Embeddings to the Documents 

def add_embeddings(documents):
    for doc in documents:
        vector= get_embedding(doc["text"])
        doc["vector"]=vector
        
    return documents

# Search the top K documents for the user query 
def search(query, documents, top_k=3):
    query_embedding= get_embedding(query)
    results=[]
    for doc in documents:
        score= cosine_similarity(query_embedding, doc["vector"])
        results.append({
            "score":float(score),
            "filename":doc["source"],
            "length":len(doc["text"])
        })
        
    
    results.sort(key= lambda x: x["score"], reverse=True)
    return results[:top_k]


# testing method 

def test(query, documents, top_k=3):
    print("User Query: ",query )
    
    results= search(query, documents, top_k)
    
    for r in results:
        print(f"Score: {r['score']:.2f} \nfileName: {r['filename']}\n length of text of document: {r['length']}\n\n\n")
        
        

documents= load_documents()
documents= add_embeddings(documents)

print(f"We have Embedded {len(documents)} documents")

query="what is the medical policy of this company "

test(query, documents, 3)

# Problems in current rag
# load_documents() -> everytime we start our server our agent knowledge base is loaded everytime 
# we already load our document and store in json format in any file 

# problem 2 -> when chunking is not done and we send (context + user query) to LLM then context is very large cause
# it is text of whole document so context window may exceeds to the llm  

# problem 3 -> irrelevant question jiska knowledge base se koi lena dena nhi hai 
# us query ke liye bhi top K documents bhej de rhe hai llm ko 



        
    










        
        
        
        
    


