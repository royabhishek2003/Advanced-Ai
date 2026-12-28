from openai import OpenAI
from dotenv import load_dotenv
import chromadb
import os 
load_dotenv()

client = OpenAI(
    base_url=os.getenv("base_url"),
    api_key=os.getenv("api_key"),
    # timeout=300.0,
    max_retries=0,
)

EMBED_MODEL= os.getenv("EMBED_MODEL")
def get_embedding(text):
    response = client.embeddings.create(
        model=EMBED_MODEL,
        input=text
    )
    return response.data[0].embedding

chroma= chromadb.PersistentClient(path="./chromadbStorage")


chunks={
    "c0":"Leave Policy - Maternity Leave\nMaternity leave is 26 weeks of paid leave for the first two children.",
    "c1":"Medical Policy - Maternity Cover\nHospitalization for childbirth is covered up to 75,000 rupees.",
    "c2":"Travel Expense - Reimbursement\nSubmit expense claims within 30 days of the trip. Approved claims are reimbur...",
    "c4":"Tech Docs - Deployment Windows\nProduction deployments are allowed on Tuesdays and Thursdays between 11 AM an..."
}

ids= list(chunks.keys())
documents= list(chunks.values())

embeddings=[]

for d in documents:
    embedding= get_embedding(d)
    embeddings.append(embedding)
    

# now chroma db will use cosine similarity by default it uses l2 (euclidean distance)
zorvex_collection = chroma.get_or_create_collection(
    name="zorvex_techhonology",
    configuration={
        "hnsw":{
            "space":"cosine"
        }
    }
    )
#it will update if an id is existing otherwise it will add a record 
zorvex_collection.upsert( 
    ids=ids,
    documents=documents,
    embeddings=embeddings
)

query="when is the production deployment allowed?"
query_embedding= get_embedding(query)

results = zorvex_collection.query(
    query_embeddings=query_embedding,
    n_results=1
)

print(results["documents"][0][0])