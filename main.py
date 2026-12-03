
from core.ollama_client import chat_stream
from core.config import SYSTEM_PROMPT_PATH

from audio.microphone import record_audio
from audio.stt import transcribe

system_prompt = SYSTEM_PROMPT_PATH.read_text(encoding="utf-8")

messages = [
    {
        "role": "system",
        "content": system_prompt
    }
]

print("ESCOTI - Local AI Agent")
print("Pulsa Enter para hablar.")
print("También puedes escribir tu mensaje.")
print("Escribe 'exit' para salir.\n")

while True:

    user_input = input("Tú: ").strip()

    if user_input.lower() == "exit":
        print("Hasta pronto.")
        break

    # Voice input
    if not user_input:

        audio = record_audio()

        user_input = transcribe(audio)

        print(f"Tú: {user_input}")

    # Ignore empty messages
    if not user_input:
        continue

    messages.append({
        "role": "user",
        "content": user_input
    })

    assistant_message = ""

    print("\nEscoti: ", end="", flush=True)

    for chunk in chat_stream(messages):

        print(chunk, end="", flush=True)

        assistant_message += chunk

    messages.append({
        "role": "assistant",
        "content": assistant_message
    })

    print("\n")
