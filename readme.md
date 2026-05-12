# Distributed RAG System with Fault-Tolerant Load Balancing

A distributed AI inference system designed for handling concurrent Large Language Model (LLM) requests using load balancing, Retrieval-Augmented Generation (RAG), Dockerized worker nodes, and heartbeat-based fault tolerance.

## This project was developed for:

CSE354 – Distributed Computing
Faculty of Engineering – Ain Shams University
2nd Semester 2025/2026

## Project Overview

This project simulates a real-world distributed AI infrastructure where multiple worker nodes process concurrent user requests.

The system includes:

Distributed request scheduling
Load balancing
Fault tolerance
Worker recovery
Retrieval-Augmented Generation (RAG)
Concurrent request simulation
Dockerized deployment
Runtime monitoring APIs

The architecture is designed to continue functioning even when worker nodes fail during execution.

## Key Features
Distributed AI Inference

Multiple worker nodes process requests in parallel.

Load Balancing

Requests are distributed using a Round Robin scheduling strategy.

Fault Tolerance

The system automatically:

Detects failed workers
Removes dead workers from scheduling
Retries failed requests
Recovers workers dynamically after restart
Heartbeat Monitoring

Each worker exposes:

GET /health

The load balancer continuously checks worker availability.

Retrieval-Augmented Generation (RAG)

The system retrieves semantic context from a vector database before sending prompts to the LLM.

Concurrent User Simulation

Multi-threaded clients simulate multiple users sending requests simultaneously.

Docker Deployment

Each worker node runs inside an isolated Docker container.

System Architecture
                +----------------------+
                |  Client Load Test    |
                |  Concurrent Threads  |
                +----------------------+
                           |
                           v
                +----------------------+
                |      Scheduler       |
                |    (Master Node)     |
                +----------------------+
                           |
                           v
                +----------------------+
                |    Load Balancer     |
                |    Round Robin       |
                +----------------------+
                  /      /    \      \
                 /      /      \      \
                v      v        v      v

          +---------+ +---------+ +---------+ +---------+
          |Worker 1 | |Worker 2 | |Worker 3 | |Worker 4 |
          +---------+ +---------+ +---------+ +---------+

                  \       |       |       /
                   \      |       |      /
                    +-------------------+
                    |   RAG + ChromaDB  |
                    | SentenceTransformer|
                    +-------------------+
## Technologies Used

Technology	Purpose
Python	Main programming language
FastAPI	REST APIs
Docker	Containerization
ChromaDB	Vector database
Sentence Transformers	Text embeddings
Ollama	Local LLM inference
Gemma3:1b	Language model
Threading	Concurrent requests
Requests	HTTP communication
Uvicorn	ASGI server

## Project Structure
<img width="322" height="657" alt="image" src="https://github.com/user-attachments/assets/3944ecb0-dbc9-4ee6-b74a-a63a23eff5f7" />


## Workflow

Request Flow
Client thread generates request
Scheduler receives request
Load balancer selects worker
Worker retrieves semantic context
LLM generates response
Response returned to client

## RAG Pipeline
<img width="360" height="231" alt="image" src="https://github.com/user-attachments/assets/f50d9a98-4692-4efd-bec0-c39c3ddc936d" />

## Fault Tolerance Mechanism
Heartbeat Monitoring

Workers expose:

### GET /health

The load balancer periodically checks worker status.

Worker Failure Detection

If a worker fails multiple heartbeat checks:

Worker is marked as dead
Removed from available worker pool
Scheduler stops sending requests to it
Automatic Request Reassignment

If a request fails:

Another active worker processes the request
No request is lost
Worker Recovery

When a worker becomes active again:

Heartbeat detects recovery
Worker re-enters scheduling pool
Requests are routed to it again automatically
Example Fault Tolerance Scenario
Initial State
Available Workers:
[worker1, worker2, worker3, worker4]
Worker Failure
worker3 stopped

Updated pool:

[worker1, worker2, worker4]

Scheduler immediately stops routing requests to worker3.

Worker Recovery
worker3 restarted

Heartbeat detects recovery:

[worker1, worker2, worker3, worker4]

Worker3 resumes processing requests automatically.

API Endpoints
Run Inference
POST /infer
Request
{
  "id": 1,
  "query": "What is a distributed system?"
}
Response
{
  "success": true,
  "worker": "worker-8001",
  "latency": 1.32,
  "result": "Generated response"
}
Worker Health Check
GET /health
Response
{
  "status": "active"
}
Worker Status Dashboard
GET /workers_status
System Metrics
GET /metrics
Load Balancing Strategy

Round Robin scheduling is implemented using:

index = (index + 1) % number_of_workers

This guarantees fair request distribution across active workers.

Running the Project
1. Clone Repository
git clone <repo-url>
cd project
2. Install Dependencies
pip install fastapi uvicorn
pip install requests python-dotenv
pip install chromadb
pip install torch
pip install sentence-transformers
3. Start Ollama

Make sure Ollama is running:

ollama serve

Pull model:

ollama pull gemma3:1b
4. Build Docker Workers
docker compose build
5. Run Worker Containers
docker compose up

Workers run on:

8001
8002
8003
8004
6. Run Main Controller
python main.py
Monitoring
Worker Status
http://127.0.0.1:8000/workers_status
Metrics
http://127.0.0.1:8000/metrics
Testing Fault Tolerance
Simulate Worker Failure

Stop a container:

docker stop worker3

Observe:

Scheduler stops sending requests to worker3
Remaining workers continue processing
Simulate Recovery

Restart container:

docker start worker3

Observe:

Heartbeat detects recovery
Worker3 resumes processing requests
Example Console Output
======================================================================
[USER 4] REQUEST COMPLETED
----------------------------------------------------------------------
Query     : What is middleware?
Worker    : worker-8002
Latency   : 1.247 sec
Success   : True
Response  : Middleware is a software layer...
======================================================================
Performance Metrics

The system tracks:

Total requests
Failed requests
Worker statistics
Worker availability
Request latency
Advantages
Distributed architecture
Fault tolerance
Worker recovery
Modular design
Dockerized deployment
Concurrent request handling
Semantic retrieval using RAG


## how to run :
first build docker:
1. docker-compose up --build
up docker :
2. docker-compose up
initiate ollama to serve all workers at the same time :
3. $env:OLLAMA_NUM_PARALLEL=4; ollama serve
run the main with number of users you want:
4. python main.py --num_user 1000
