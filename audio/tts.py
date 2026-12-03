
import numpy as np
import sounddevice as sd

from core.windows_audio import configure_ffmpeg

from core.config import (
    TTS_MODEL,
    TTS_DEVICE,
    TTS_LANGUAGE,
    TTS_SPEAKER,
    VOICE_REFERENCE,
    VOICE_CACHE_DIR
)

configure_ffmpeg()

from TTS.api import TTS

print("Cargando XTTS v2...")

model = TTS(TTS_MODEL).to(TTS_DEVICE)

VOICE_CACHE_DIR.mkdir(parents=True, exist_ok=True)

sample_rate = model.synthesizer.output_sample_rate


def synthesize(text):

    cache_file = VOICE_CACHE_DIR / f"{TTS_SPEAKER}.pth"

    if cache_file.exists():

        audio = model.tts(
            text=text,
            speaker=TTS_SPEAKER,
            language=TTS_LANGUAGE,
            voice_dir=str(VOICE_CACHE_DIR)
        )

    else:

        audio = model.tts(
            text=text,
            speaker=TTS_SPEAKER,
            speaker_wav=str(VOICE_REFERENCE),
            language=TTS_LANGUAGE,
            voice_dir=str(VOICE_CACHE_DIR)
        )

    return np.asarray(audio, dtype="float32")


def speak(text):

    audio = synthesize(text)

    sd.play(audio, sample_rate)

    sd.wait()
