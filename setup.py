import os
import subprocess


os.environ['OLLAMA_NUM_PARALLEL'] = '3' 
# Worker 1 on Port 8001
subprocess.Popen(["uvicorn", "client.load_generator:app", "--host", "0.0.0.0", "--port", "8001"])
# Worker 2 on Port 8002
subprocess.Popen(["uvicorn", "client.load_generator:app", "--host", "0.0.0.0", "--port", "8002"])
# Worker 3 on Port 8003
subprocess.Popen(["uvicorn", "client.load_generator:app", "--host", "0.0.0.0", "--port", "8003"])

subprocess.Popen(["uvicorn", "client.load_generator:app", "--host", "0.0.0.0", "--port", "8000"])
