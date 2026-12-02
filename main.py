import requests

url = "http://localhost:11434/api/chat"

messages = []

print("ESCOTI - Local AI Agent")
print("Escribe 'exit' para salir.\n")

while True:

    user_input = input("Tú: ")

    if user_input.lower().strip() == "exit":
        print("Hasta pronto.")
        break

    messages.append({
        "role": "user",
        "content": user_input
    })

    payload = {
        "model": "qwen3.5:9b",
        "messages": messages,
        "stream": False,
        "think": False
    }

    response = requests.post(url, json=payload, timeout=120)
    response.raise_for_status()

    result = response.json()

    assistant_message = result["message"]["content"]

    messages.append({
        "role": "assistant",
        "content": assistant_message
    })

    print(f"\nEscoti: {assistant_message}\n")