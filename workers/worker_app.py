import os
import time
from fastapi import FastAPI
from rag.retriever import retrieve_context
from llm.inference import run_llm
from common.models import Request
app = FastAPI()


def get_worker_id():
    port = os.environ.get("PORT", "unknown")
    return f"worker-{port}"


# one of main endpoints here: it retrieves the context , sends it and the query to the llm and returns the result
@app.post("/infer")
def infer(request: Request):
    start = time.time()

    try:
        context = retrieve_context(request.query)
        result = run_llm(request.query, context)
        if result is None or (isinstance(result, str) and not result.strip()):
            raise RuntimeError("Invalid or empty LLM result")

        latency = time.time() - start
        return {
            "success": True,
            "worker": get_worker_id(),
            "id": request.id,
            "result": result,
            "latency": latency,
            "error": None
        }
    except Exception as e:
        latency = time.time() - start
        return {
            "success": False,
            "worker": get_worker_id(),
            "id": request.id,
            "result": None,
            "latency": latency,
            "error": str(e)
        }

# track health of one worker
@app.get("/health")
def health():
    try:
        return {"status": "active", "worker": get_worker_id()}
    except Exception as e:
        return {"status": "dead"}

