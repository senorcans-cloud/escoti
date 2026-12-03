import sounddevice as sd
import numpy as np

SAMPLE_RATE = 16000
DURATION = 5
CHANNELS = 1

print("Grabando...")

audio = sd.rec(
    int(SAMPLE_RATE * DURATION),
    samplerate=SAMPLE_RATE,
    channels=CHANNELS,
    dtype="int16"
)

sd.wait()

print("Grabación terminada.")

print("Audio shape:", audio.shape)
print("Total samples:", audio.size)

print("Reproduciendo audio...")

sd.play(audio, SAMPLE_RATE)
sd.wait()

print("Fin.")