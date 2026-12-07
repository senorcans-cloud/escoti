
import re
import unicodedata

from audio.microphone import record_audio
from audio.stt import transcribe


WAKE_WORDS = (
    "hola escoti",
    "hola scoti",
    "hola scotty",
    "hola escotty",
    "hola escote",
    "hola scottie",
)


def normalize(text):

    text = text.lower()

    text = unicodedata.normalize("NFD", text)

    text = "".join(
        char for char in text
        if not unicodedata.combining(char)
    )

    text = re.sub(r"[^\w\s]", " ", text)

    return " ".join(text.split())


def wait_for_wake_word():

    print("\nESCOTI en espera.")
    print("Di 'Hola, Escoti' para activarlo.")
    print("Pulsa Ctrl+C para salir.")

    while True:

        audio = record_audio()

        if audio.size == 0:
            continue

        text = transcribe(audio)

        normalized = normalize(text)

        for wake_word in WAKE_WORDS:

            if (
                normalized == wake_word
                or normalized.startswith(wake_word + " ")
            ):

                command = normalized[len(wake_word):].strip()

                print("\nWake word detectada.")

                return command
