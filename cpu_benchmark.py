
import time
import sys
import torch

threads = int(sys.argv[1])

torch.set_num_threads(threads)
torch.set_num_interop_threads(1)

from audio.tts import synthesize, sample_rate


text = (
    "La inteligencia y el conocimiento "
    "son dos conceptos diferentes."
)

print(f"\nCPU Threads: {torch.get_num_threads()}")
print(f"Interop Threads: {torch.get_num_interop_threads()}")

print("\nCalentando el modelo...")
synthesize("Hola, amigo mío.")

results = []

for i in range(3):

    start = time.perf_counter()

    audio = synthesize(text)

    elapsed = time.perf_counter() - start

    duration = len(audio) / sample_rate

    rtf = elapsed / duration

    results.append(rtf)

    print(f"\nPrueba {i + 1}")
    print(f"Síntesis: {elapsed:.2f} s")
    print(f"Audio: {duration:.2f} s")
    print(f"RTF: {rtf:.2f}")

average = sum(results) / len(results)

print(f"\nRTF medio: {average:.2f}")

