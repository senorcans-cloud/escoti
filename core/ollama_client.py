import json
import requests

from core.config import (
    OLLAMA_URL,
    OLLAMA_MODEL,
    OLLAMA_TIMEOUT,
    OLLAMA_THINK,
    OLLAMA_STREAM
)
def chat_stream(messages):

    payload = {
        "model": OLLAMA_MODEL,
        "messages": messages,
        "stream": True,
        "think": OLLAMA_THINK
    }

    with requests.post(
        OLLAMA_URL,
        json=payload,
        stream=True,
        timeout=OLLAMA_TIMEOUT
    ) as response:

        response.raise_for_status()

        for line in response.iter_lines():

            if line:
                chunk = json.loads(line)

                content = chunk["message"]["content"]

                if content:
                    yield content

