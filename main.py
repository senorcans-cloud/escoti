from core.ollama_client import chat
from core.config import SYSTEM_PROMPT_PATH

system_prompt = SYSTEM_PROMPT_PATH.read_text(encoding="utf-8")

messages = [
    {
        "role": "system",
        "content": system_prompt
    }
]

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

    assistant_message = chat(messages)

    messages.append({
        "role": "assistant",
        "content": assistant_message
    })

    print(f"\nEscoti: {assistant_message}\n")