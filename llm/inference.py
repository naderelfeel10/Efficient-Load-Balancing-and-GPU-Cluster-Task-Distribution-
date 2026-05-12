import os
import requests
import json

def run_llm(query, context):
    base_url = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
    url = f"{base_url.rstrip('/')}/api/generate"
    
    full_prompt = f"Context: {context}\n\nQuestion: {query}"

    payload = {
        "model": "gemma3:270m",
        "prompt": full_prompt,
        "stream": False
    }

    try:
        r = requests.post(url, json=payload, timeout=1000)

        if r.status_code != 200:
            raise RuntimeError(f"Ollama returned {r.status_code}: {r.text}")

        data = r.json()
        actual_answer = data.get('response', '')
        if not isinstance(actual_answer, str) or not actual_answer.strip():
            raise RuntimeError("Ollama returned an empty response")

        print(f"Ollama resp : {actual_answer}")
        return actual_answer
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"failed to connect to ollama: {e}") from e
    
