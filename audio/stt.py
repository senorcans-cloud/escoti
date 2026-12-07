
from faster_whisper import WhisperModel

from core.config import (
    WHISPER_MODEL,
    WHISPER_DEVICE,
    WHISPER_COMPUTE_TYPE,
    WHISPER_LANGUAGE
)


print("Cargando Whisper...")

model = WhisperModel(
    WHISPER_MODEL,
    device=WHISPER_DEVICE,
    compute_type=WHISPER_COMPUTE_TYPE,
    local_files_only=True
)


def transcribe(audio):

    segments, info = model.transcribe(
        audio,
        language=WHISPER_LANGUAGE,
        beam_size=1
    )

    text = ""

    for segment in segments:

        text += segment.text

    return text.strip()
