
import threading
import queue
import time

from audio.tts import speak


speech_queue = queue.Queue()


def speech_worker():

    while True:

        text = speech_queue.get()

        try:

            if text is None:
                break

            speak(text)

        finally:

            speech_queue.task_done()


worker = threading.Thread(target=speech_worker)

worker.start()


sentences = [
    "Hola, amigo mío.",
    "La libertad exige responsabilidad.",
    "El conocimiento comienza con la curiosidad."
]


for sentence in sentences:

    print(f"Enviando frase: {sentence}")

    speech_queue.put(sentence)

    time.sleep(1)


speech_queue.put(None)

speech_queue.join()

worker.join()

print("Todas las frases reproducidas.")
