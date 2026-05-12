import os
from lb.load_balancer import LoadBalancer
from master.scheduler import Scheduler
from client.load_generator import run_load_test
import argparse
import uvicorn
from fastapi import FastAPI
import threading 

app = FastAPI()
scheduler = None

# i need to display the status of the 4 workers all the time
@app.get("/workers_status")
def display_status():
    global scheduler
    if scheduler is None:
        return {"error": "Scheduler not initialized"}
    
    with scheduler.lb.lock:
        return {
            "alive": [scheduler.lb._worker_key(w) for w in scheduler.lb.available_workers],
            "dead": [scheduler.lb._worker_key(w) for w in list(scheduler.lb.dead_workers)],
            "stats": scheduler.lb.get_stats()
        }
    

@app.get("/metrics") 
def metrics():
    global scheduler
    if scheduler is None:
        return {"error": "Scheduler not initialized"}
    
    with scheduler.lb.lock:
        return scheduler.get_metrics()

def main():
    parser = argparse.ArgumentParser(description="Distributed RAG Client")

    parser.add_argument(
        "--num_user", 
        type=int, 
        default=10, 
        help="Number of requests to send (default: 10)"
    )

    args = parser.parse_args()

    total_requests = args.num_user

    worker_urls = os.environ.get(
        "WORKER_URLS",
        "http://localhost:8001,http://localhost:8002,http://localhost:8003,http://localhost:8004"
    )

    workers = [url.strip() for url in worker_urls.split(",") if url.strip()]

    lb = LoadBalancer(workers)
    global scheduler
    scheduler = Scheduler(lb)
    #run_load_test(scheduler, num_users=total_requests)


    # Start the load test in its own thread so it doesn't block the main thread
    test_thread = threading.Thread(target=run_load_test, args=(scheduler, total_requests))
    test_thread.start()

    print("master dashboard API starting on http://127.0.0.1:8000")

    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="error")


if __name__ == "__main__":
    print("nader elfeel")
    main()