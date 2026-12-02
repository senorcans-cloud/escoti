import requests

from core.config import (
    OLLAMA_URL,
    OLLAMA_MODEL,
    OLLAMA_TIMEOUT,
    OLLAMA_THINK,
    OLLAMA_STREAM
)


def chat(messages):

    payload = {
        "model": OLLAMA_MODEL,
        "messages": messages,
        "stream": OLLAMA_STREAM,
        "think": OLLAMA_THINK
    }

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=OLLAMA_TIMEOUT
    )

    response.raise_for_status()

    result = response.json()

    return result["message"]["content"]