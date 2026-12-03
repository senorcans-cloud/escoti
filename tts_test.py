
import time

from audio.tts import speak

while True:

    text = input("Texto: ").strip()

    if text.lower() == "exit":
        break

    if not text:
        continue

    start = time.perf_counter()

    speak(text)

    elapsed = time.perf_counter() - start

    print(f"Tiempo total: {elapsed:.2f} segundos")

