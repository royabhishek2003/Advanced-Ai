import json
import logging
import numpy
from openai import OpenAI
from dotenv import load_dotenv
import os 
load_dotenv() # now it loads all key pair value in dotenv in process environment

logger= logging.getLogger(__name__)
client = OpenAI(
    base_url=os.getenv("base_url"),
    api_key=os.getenv("api_key"),
    # timeout=300.0,
    max_retries=0,
)

EMBED_MODEL= os.getenv("EMBED_MODEL")
KB_FOLDER= os.getenv("KB_FOLDER")
VECTOR_STORE_FILE= os.getenv("VECTOR_STORE_FILE")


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

def add_embeddings(chunks):
    for chunk in chunks:
        vector= get_embedding(chunk["text"])
        chunk["vector"]=vector
        
    return chunks



def dochunking(document):
    chunk=[]
    chunkid=0
    for part in document["text"].split("\n"):
        chunk.append({
            "source":document["source"],
            "chunkid":chunkid,
            "text":part
        })
        chunkid+=1
        
    return chunk
        


def load_chunk():
    chunks=[]
    documents= load_documents()
    
    for doc in documents:
        chunks.extend(dochunking(doc))
        
    return chunks


        
def save_vector_store(chunks):
    with open(VECTOR_STORE_FILE, "w", encoding="utf-8") as f:
        json.dump(chunks,f, indent=4)
        
def load_vector_store():
    with open(VECTOR_STORE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)
        

def load_chunks():
    chunks=[]
    if os.path.exists(VECTOR_STORE_FILE):
        chunks= load_vector_store()
        logger.info(f"Loaded {len(chunks)} from the vector store")
    else:
        chunks= load_chunk()
        chunks= add_embeddings(chunks)
        save_vector_store(chunks)
        logger.info(f"We have Embedded {len(chunks)} chunks")
        logger.info("create chunk for the first time and store in vector store")
    return chunks
        
        
chunks= load_chunks()

def search(query, top_k=3):
    query_embedding= get_embedding(query)
    results=[]
    for chunk in chunks:
        score= cosine_similarity(query_embedding, chunk["vector"])
        results.append({
            "score":float(score),
            "filename":chunk["source"],
            "chunkid":chunk["chunkid"],
            "length":len(chunk["text"]),
            "text":chunk["text"]
        })
        
    
    results.sort(key= lambda x: x["score"], reverse=True)
    return results[:top_k]



# we copare query embedding with every chunks which is slow if we have millions of chunks 
