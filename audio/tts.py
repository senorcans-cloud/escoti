import torch

from core.config import (
    TTS_CPU_THREADS,
    TTS_INTEROP_THREADS
)

torch.set_num_threads(TTS_CPU_THREADS)
torch.set_num_interop_threads(TTS_INTEROP_THREADS)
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


def play_audio(audio):

    sd.play(audio, sample_rate)

    sd.wait()


def speak(text):

    audio = synthesize(text)

    play_audio(audio)


def synthesize_stream(text):

    from core.config import TTS_STREAM_CHUNK_SIZE

    xtts = model.synthesizer.tts_model

    cache_path = VOICE_CACHE_DIR / f"{TTS_SPEAKER}.pth"

    # Ensure the voice cache exists
    if not cache_path.exists():
        yield synthesize(text)
        return

    voice = torch.load(
        cache_path,
        map_location="cpu",
        weights_only=True
    )

    chunks = xtts.inference_stream(
        text,
        TTS_LANGUAGE,
        voice["gpt_conditioning_latents"],
        voice["speaker_embedding"],
        stream_chunk_size=TTS_STREAM_CHUNK_SIZE
    )

    for chunk in chunks:

        audio = chunk.detach().cpu().numpy()

        yield audio.astype("float32").flatten()
