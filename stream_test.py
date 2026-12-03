import requests
import json

from core.config import OLLAMA_URL, OLLAMA_MODEL

payload = {
    "model": OLLAMA_MODEL,
    "messages": [
        {
            "role": "user",
            "content": "Explícame brevemente qué es la libertad."
        }
    ],
    "stream": True,
    "think": False
}

with requests.post(
    OLLAMA_URL,
    json=payload,
    stream=True,
    timeout=120
) as response:

    response.raise_for_status()

    for line in response.iter_lines():

        if line:
            chunk = json.loads(line)

            print(chunk["message"]["content"], end="", flush=True)