import chromadb
from dotenv import load_dotenv

load_dotenv()

# setting the environment

DATA_PATH = r"docs"
CHROMA_PATH = r"chroma_db"

chroma_client = chromadb.PersistentClient(path=CHROMA_PATH)

collection = chroma_client.get_or_create_collection(name="queryContext")


user_query = input("What is distributed systems?\n\n")

results = collection.query(
    query_texts=[user_query],
    n_results=4
)
#print(results)
print(results['documents'])
#print(results['metadatas'])
