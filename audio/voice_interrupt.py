
import numpy as np
import sounddevice as sd

from collections import deque

from audio.vad import detect_speech, reset
from audio.stt import transcribe
from audio.wake_word import normalize

from core.config import (
    SAMPLE_RATE,
    VAD_CHUNK_SIZE
)


INTERRUPT_COMMANDS = {
    "escoti para",
    "escoti espera",
    "escoti detente",
    "escoti silencio",
    "scotty para",
    "scotty espera",
    "escotty para",
    "escotty espera",
    "escote para",
    "escote espera"
}

SILENCE_SECONDS = 0.5
MAX_COMMAND_SECONDS = 4.0


def monitor_voice(stop_event, on_interrupt):

    chunk_duration = VAD_CHUNK_SIZE / SAMPLE_RATE

    prebuffer = deque(
        maxlen=int(0.4 / chunk_duration)
    )

    frames = []
    speaking = False
    silence = 0.0

    reset()

    try:

        with sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="float32",
            blocksize=VAD_CHUNK_SIZE
        ) as stream:

            while not stop_event.is_set():

                audio, overflowed = stream.read(
                    VAD_CHUNK_SIZE
                )

                audio = audio.flatten()

                speech_detected = detect_speech(audio)

                if not speaking:

                    prebuffer.append(audio)

                    if speech_detected:

                        speaking = True
                        frames = list(prebuffer)
                        silence = 0.0

                else:

                    frames.append(audio)

                    if speech_detected:
                        silence = 0.0
                    else:
                        silence += chunk_duration

                    duration = (
                        len(frames) * chunk_duration
                    )

                    if (
                        silence >= SILENCE_SECONDS
                        or duration >= MAX_COMMAND_SECONDS
                    ):

                        recording = np.concatenate(frames)

                        if stop_event.is_set():
                            break

                        text = normalize(
                            transcribe(recording)
                        )

                        if stop_event.is_set():
                            break

                        if text in INTERRUPT_COMMANDS:

                            on_interrupt()

                            return

                        frames = []
                        prebuffer.clear()

                        speaking = False
                        silence = 0.0

                        reset()

    finally:

        reset()
