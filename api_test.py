import requests

url = "http://localhost:11434/api/chat"

payload = {
    "model": "qwen3.5:9b",
    "messages": [
        {
            "role": "user",
            "content": "Hola, ¿quién eres?"
        }
    ],
    "stream": False,
    "think": False
}

response = requests.post(url, json=payload, timeout=120)

response.raise_for_status()

result = response.json()

print(result["message"]["content"])