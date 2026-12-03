
import torch

from silero_vad import load_silero_vad

from core.config import (
    SAMPLE_RATE,
    VAD_THRESHOLD
)


print("Cargando Silero VAD...")

model = load_silero_vad(onnx=True)


def reset():

    model.reset_states()


def detect_speech(audio):

    tensor = torch.from_numpy(audio)

    probability = model(
        tensor,
        SAMPLE_RATE
    ).item()

    return probability >= VAD_THRESHOLD
