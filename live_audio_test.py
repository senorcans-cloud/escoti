
import time
import queue
import threading
import sounddevice as sd

from audio.tts import synthesize_stream, sample_rate


audio_queue = queue.Queue()


def generate():

    try:

        for chunk in synthesize_stream(text):

            audio_queue.put(chunk)

    finally:

        audio_queue.put(None)


text = (
    "La inteligencia y el conocimiento "
    "son dos conceptos diferentes."
)

print("Generando audio en streaming...")

start = time.perf_counter()

worker = threading.Thread(target=generate)

worker.start()

first_audio = True

with sd.OutputStream(
    samplerate=sample_rate,
    channels=1,
    dtype="float32"
) as stream:

    while True:

        audio = audio_queue.get()

        if audio is None:
            break

        if first_audio:

            time.sleep(0.5)

            elapsed = time.perf_counter() - start

            print(f"Inicio de voz: {elapsed:.2f} s")

            first_audio = False

        stream.write(audio.reshape(-1, 1))


worker.join()

elapsed = time.perf_counter() - start

print(f"Tiempo total: {elapsed:.2f} s")
