
from core.ollama_client import chat_stream
from core.config import SYSTEM_PROMPT_PATH, VOICE_ENABLED

from audio.microphone import record_audio
from audio.stt import transcribe
from audio.sentence_buffer import SentenceBuffer


# Initialize speech worker

speech = None

if VOICE_ENABLED:

    from audio.speech_worker import SpeechWorker

    speech = SpeechWorker()


# Load system prompt

system_prompt = SYSTEM_PROMPT_PATH.read_text(
    encoding="utf-8"
)

messages = [
    {
        "role": "system",
        "content": system_prompt
    }
]


# Application interface

print("\nESCOTI - Local AI Agent")
print("Pulsa Enter para hablar.")
print("También puedes escribir tu mensaje.")
print("Escribe 'exit' para salir.\n")


# Main conversation loop

while True:

    user_input = input("Tú: ").strip()

    # Voice input with VAD

    if not user_input:

        audio = record_audio()

        if audio.size == 0:
            continue

        user_input = transcribe(audio)

        print(f"Tú: {user_input}")

    # Exit command

    if user_input.lower() == "exit":

        print("Hasta pronto.")

        if speech is not None:
            speech.stop()

        break

    # Ignore empty messages

    if not user_input:
        continue

    # Add user message to conversation

    messages.append({
        "role": "user",
        "content": user_input
    })

    assistant_message = ""

    buffer = SentenceBuffer()

    print("\nEscoti: ", end="", flush=True)

    # Generate and stream response

    for chunk in chat_stream(messages):

        print(chunk, end="", flush=True)

        assistant_message += chunk

        if speech is not None:

            sentences = buffer.add(chunk)

            for sentence in sentences:

                speech.add(sentence)

    # Process remaining text

    if speech is not None:

        remaining = buffer.flush()

        if remaining:

            speech.add(remaining)

    # Save assistant response

    messages.append({
        "role": "assistant",
        "content": assistant_message
    })

    print("\n")

    # Wait until speech finishes

    if speech is not None:

        speech.wait()
