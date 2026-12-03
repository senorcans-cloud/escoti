
import time
import sounddevice as sd

from audio.tts import synthesize, sample_rate


sentences = [
    "Hola, amigo mío. ¿En qué puedo ayudarte?",
    "La inteligencia y el conocimiento son dos conceptos diferentes.",
    "La experiencia nos permite comprender aquello que la teoría solamente describe."
]


for index, sentence in enumerate(sentences, start=1):

    print(f"\nPrueba {index}")
    print(f"Texto: {sentence}")

    start = time.perf_counter()

    audio = synthesize(sentence)

    elapsed = time.perf_counter() - start

    duration = len(audio) / sample_rate

    rtf = elapsed / duration

    print(f"Caracteres: {len(sentence)}")
    print(f"Tiempo de síntesis: {elapsed:.2f} s")
    print(f"Duración del audio: {duration:.2f} s")
    print(f"Real-Time Factor: {rtf:.2f}")

    sd.play(audio, sample_rate)
    sd.wait()
