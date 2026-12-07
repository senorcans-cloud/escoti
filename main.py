
import argparse

from core.ollama_client import chat_stream
from core.config import SYSTEM_PROMPT_PATH, VOICE_ENABLED
from core.interrupt import InterruptMonitor

from audio.microphone import record_audio
from audio.stt import transcribe
from audio.sentence_buffer import SentenceBuffer
from audio.wake_word import wait_for_wake_word, normalize


# Application arguments

parser = argparse.ArgumentParser(
    description="ESCOTI - Local AI Agent"
)

parser.add_argument(
    "--wake",
    action="store_true",
    help="Enable voice activation"
)

args = parser.parse_args()


# Initialize speech worker

speech = None

if VOICE_ENABLED:

    from audio.speech_worker import SpeechWorker

    speech = SpeechWorker()


# Load personality

system_prompt = SYSTEM_PROMPT_PATH.read_text(
    encoding="utf-8"
)

messages = [
    {
        "role": "system",
        "content": system_prompt
    }
]


# Local commands

SLEEP_COMMANDS = (
    "hasta luego",
    "gracias escoti",
    "descansa",
    "vuelve a dormir",
    "hasta pronto"
)

EXIT_COMMANDS = (
    "exit",
    "salir",
    "cerrar escoti",
    "apagar escoti"
)

RESET_COMMANDS = (
    "nueva conversacion",
    "reiniciar conversacion",
    "olvida la conversacion"
)


# Session state

active = False
running = True


# Voice input

def listen():

    print("\n[LISTENING]")

    audio = record_audio()

    if audio.size == 0:
        return ""

    text = transcribe(audio).strip()

    print(f"Tú: {text}")

    return text


# Local voice response

def speak_message(text):

    print(f"\nEscoti: {text}")

    if speech is not None:

        speech.reset()
        speech.add(text)
        speech.wait()


# Reset conversation

def reset_conversation():

    messages.clear()

    messages.append({
        "role": "system",
        "content": system_prompt
    })


# LLM response with interruption support

def respond(user_input):

    if speech is not None:
        speech.reset()

    messages.append({
        "role": "user",
        "content": user_input
    })

    assistant_message = ""

    buffer = SentenceBuffer()

    monitor = InterruptMonitor(
        on_interrupt=(
            speech.cancel
            if speech is not None else None
        )
    )

    monitor.start()

    response_stream = chat_stream(messages)

    print("\n[THINKING]")
    print("Pulsa ESC para interrumpir.")
    print("Escoti: ", end="", flush=True)

    try:

        try:

            for chunk in response_stream:

                if monitor.is_cancelled():
                    break

                print(chunk, end="", flush=True)

                assistant_message += chunk

                if speech is not None:

                    for sentence in buffer.add(chunk):

                        speech.add(sentence)

        finally:

            response_stream.close()

        if speech is not None:

            if monitor.is_cancelled():

                speech.cancel()

            else:

                remaining = buffer.flush()

                if remaining:
                    speech.add(remaining)

            print("\n[SPEAKING / FINISHING AUDIO]")

            speech.wait()

    except BaseException:

        if speech is not None:
            speech.cancel()

        raise

    finally:

        monitor.stop()

    if monitor.is_cancelled():

        # Discard the interrupted conversation turn
        messages.pop()

        print("\nRespuesta interrumpida.")

    else:

        messages.append({
            "role": "assistant",
            "content": assistant_message
        })

    print()


# Application interface

print("\nESCOTI - Local AI Agent")

if args.wake:

    print("Wake Word Mode enabled.")
    print("Continuous Conversation enabled.")

else:

    print("Manual Mode enabled.")
    print("Pulsa Enter para hablar.")
    print("También puedes escribir tu mensaje.")
    print("Escribe 'exit' para salir.")

print("Pulsa ESC para interrumpir una respuesta.")


# Main application loop

try:

    while running:

        if args.wake:

            if not active:

                print("\n[IDLE]")

                user_input = wait_for_wake_word()

                active = True

                print("[ACTIVE]")

                if not user_input:

                    speak_message("Te escucho.")
                    continue

                print(f"Tú: {user_input}")

            else:

                user_input = listen()

                if not user_input:

                    print(
                        "\nSesión finalizada por inactividad."
                    )

                    active = False
                    continue

        else:

            user_input = input("\nTú: ").strip()

            if not user_input:
                user_input = listen()

        if not user_input:
            continue

        command = normalize(user_input)

        if command in EXIT_COMMANDS:

            running = False
            break

        if command in SLEEP_COMMANDS:

            speak_message("Hasta luego, amigo mío.")

            active = False
            continue

        if command in RESET_COMMANDS:

            reset_conversation()

            speak_message("Comencemos de nuevo.")

            continue

        respond(user_input)


except KeyboardInterrupt:

    print("\nInterrupción solicitada.")


finally:

    if speech is not None:
        speech.stop()

    print("\nHasta pronto.")
