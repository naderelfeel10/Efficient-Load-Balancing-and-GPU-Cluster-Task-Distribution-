import os
import time
from common.models import Request
from rag.retriever import retrieve_context
from llm.inference import run_llm 

worker_status = ['alive', 'dead']
class GPUWorker:
    def __init__(self, worker_id):
        self.worker_id = worker_id
        self.status = worker_status[0]

    def update_status(self, new_status):
        self.status = new_status
        
    def process(self, request:Request ):
        try:

            start = time.time()

            print(f"[worker {self.worker_id}] processing {request.id}")

            context = retrieve_context(request.query)
            result = run_llm(request.query, context)
            latency = time.time() - start

            if result is None or (isinstance(result, str) and not result.strip()):
                raise RuntimeError("Invalid or empty LLM result")

            return {
                "success": True,
                "worker": self.worker_id,
                "id": request.id,
                "result": result,
                "latency": latency,
                #"context":context[0],
                "error": None
            }
        
        except Exception as e:
            latency = time.time() - start
            return {
                "success": False,
                "id":request.id,
                "error": str(e),
                "latency": latency,
                "worker": self.worker_id
            }


