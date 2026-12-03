import sys

chunk_size = int(sys.argv[1])
import time
import torch

from audio.tts import model, sample_rate

from core.config import (
    TTS_LANGUAGE,
    TTS_SPEAKER,
    VOICE_CACHE_DIR
)


xtts = model.synthesizer.tts_model

cache_path = VOICE_CACHE_DIR / f"{TTS_SPEAKER}.pth"

voice = torch.load(
    cache_path,
    map_location="cpu",
    weights_only=True
)

gpt_cond_latent = voice["gpt_conditioning_latents"]

speaker_embedding = voice["speaker_embedding"]


text = (
    "La inteligencia y el conocimiento "
    "son dos conceptos diferentes."
)

print("\nIniciando streaming de audio...")

torch.manual_seed(42)
start = time.perf_counter()

chunks = xtts.inference_stream(
    text,
    TTS_LANGUAGE,
    gpt_cond_latent,
    speaker_embedding,
    stream_chunk_size=chunk_size
)

total_samples = 0

for index, chunk in enumerate(chunks):

    elapsed = time.perf_counter() - start

    if index == 0:

        print(f"Primer audio disponible: {elapsed:.2f} s")

    total_samples += chunk.numel()

    print(
        f"Chunk {index + 1}: "
        f"{chunk.numel()} muestras | "
        f"{elapsed:.2f} s"
    )


elapsed = time.perf_counter() - start

duration = total_samples / sample_rate

print(f"\nTiempo total de síntesis: {elapsed:.2f} s")
print(f"Duración del audio: {duration:.2f} s")
print(f"Real-Time Factor: {elapsed / duration:.2f}")
