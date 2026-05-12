
import os
import threading
import requests
from fastapi import FastAPI
from workers.gpu_worker import GPUWorker
from lb.load_balancer import LoadBalancer
from master.scheduler import Scheduler
from rag.fill_db import setup_rag
import json

from common import conf
from common.models import Request,Response


app = FastAPI()

@app.post("/ask_llm")
async def inferr(request: Request):
    #return await worker.process(request)
    return await app.scheduler.handle_request(request)


#@app.get("/metrics")
#async def get_stats():
#    return app.state.scheduler.get_metrics()


@app.get("/health")
async def health():
    return {"status": "active", "workers": len(app.state.scheduler.lb.workers)}

