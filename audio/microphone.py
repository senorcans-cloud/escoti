
import sounddevice as sd

from core.config import (
    SAMPLE_RATE,
    AUDIO_CHANNELS,
    RECORD_DURATION
)


def record_audio():

    print("Escuchando...")

    audio = sd.rec(
        SAMPLE_RATE * RECORD_DURATION,
        samplerate=SAMPLE_RATE,
        channels=AUDIO_CHANNELS,
        dtype="float32"
    )

    sd.wait()

    return audio.flatten()
