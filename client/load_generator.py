import threading
from common.models import Request
from fastapi import FastAPI
import uvicorn
import time

import configparser
config = configparser.ConfigParser()
config.read('config_file.conf')

app = FastAPI()
scheduler = None

# an array to choose the next query from
queries = [
    f"What is a distributed system?",
    f"What is the difference between a distributed system and a centralized system?",
    f"What are the three perspectives on distributed systems mentioned in Chapter 01?",
    f"Explain the concept of distribution transparency.",
    f"What is middleware and what is its primary purpose?",
    f"When does a decentralized system become a distributed system?",
    f"What is the difference between synchronous and asynchronous communication?",
    f"Describe the client-server architecture model.",
    f"What are the common organizations or architectures of a distributed system?",
    f"What is the role of a stub in Remote Procedure Call (RPC)?"
]

#sends a request to the user and prints the response 
def simulate_user(scheduler, user_id):
    
    query = queries[user_id % len(queries)]
    
    request = Request(id=user_id, query=query)
    response = scheduler.handle_request(request)

    if not response.get('error'):
        scheduler.lb.update_latency(response['latency'])

    print(f"[client] response {response['id']} | latency : {response['latency'] :.3f} ")
    if(response['error']):
        print(response['error'])
    else:
        print(f"| response : {response['result']}")


# sends a request to the scheduler and prints the response
def simulate_user_good_printing(scheduler, user_id):

    query = queries[user_id % len(queries)]

    request = Request(id=user_id, query=query)
    response = scheduler.handle_request(request)

    if not response.get('error'):
        scheduler.lb.update_latency(response['latency'])

    print("\n" + "=" * 70)
    print(f"[USER {user_id}] REQUEST COMPLETED")
    print("-" * 70)

    print(f"Query     : {query}")
    print(f"Worker    : {response.get('worker')}")
    print(f"Latency   : {response['latency']:.3f} sec")
    print(f"Success   : {response.get('success')}")

    if response.get('error'):
        print(f"Error     : {response['error']}")
    else:
        print(f"Response  : {response['result']}")

    print("=" * 70)


def start_server():
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="error", access_log=False)



# run all users we have all together on diff threads

def run_load_test(scheduler, num_users):
    num_batches = 3
    users_per_batch = num_users // num_batches
    remainder = num_users % num_batches 
    
    all_threads = []
    for j in range(num_batches):
        batch_threads = []
        
        current_batch_size = users_per_batch
        if j == num_batches - 1:
            current_batch_size += remainder

        print(f"---starting Batch {j +1}({current_batch_size}users)---")

        for i in range(current_batch_size):

            user_id = j * users_per_batch + i
            t = threading.Thread(target=simulate_user_good_printing, args=(scheduler, user_id))
            batch_threads.append(t)
            all_threads.append(t)
            t.start()

        print(f"------batch {j+1} finished. workers cooling down------")
        time.sleep(10)

    for t in all_threads:
        t.join()




    

    metrics = scheduler.get_metrics()


    #print(metrics)
    print("\nWorker stats:")
    for worker, stats in metrics.get("worker_stats", {}).items():
        print(f"{worker}: {stats['requests']} requests, {stats['failed_requests']} failed")

    print("alive : ",scheduler.lb.get_available_workers())
    print("dead : ",scheduler.lb.get_dead_workers())
    print("avg latency : ", scheduler.lb.get_total_latency()/num_users)



