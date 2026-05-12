from fastapi import FastAPI
import socket
app = FastAPI()

print("Loading model...")

@app.get("/home/")
def home(query:str):
    return {
        "result" : "elfeel is the greatest ever",
        "id":socket.gethostname(),
        "query" : query
    }