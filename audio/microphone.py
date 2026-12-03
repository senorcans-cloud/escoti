
import math
import numpy as np
import sounddevice as sd

from collections import deque

from audio.vad import detect_speech, reset

from core.config import (
    SAMPLE_RATE,
    AUDIO_CHANNELS,
    VAD_CHUNK_SIZE,
    VAD_SILENCE_DURATION,
    VAD_MAX_RECORD_DURATION,
    VAD_START_TIMEOUT,
    VAD_PREBUFFER_SECONDS
)


def record_audio():

    reset()

    chunk_duration = VAD_CHUNK_SIZE / SAMPLE_RATE

    prebuffer = deque(
        maxlen=max(
            1,
            math.ceil(
                VAD_PREBUFFER_SECONDS / chunk_duration
            )
        )
    )

    frames = []

    speech_started = False

    silence_duration = 0
    waiting_duration = 0
    recording_duration = 0

    print("Escuchando...")

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=AUDIO_CHANNELS,
        dtype="float32",
        blocksize=VAD_CHUNK_SIZE
    ) as stream:

        while True:

            audio, overflowed = stream.read(
                VAD_CHUNK_SIZE
            )

            if overflowed:
                print("Advertencia: audio perdido.")

            audio = audio.flatten()

            speech = detect_speech(audio)

            if not speech_started:

                prebuffer.append(audio)

                waiting_duration += chunk_duration

                if speech:

                    speech_started = True

                    frames.extend(prebuffer)

                    recording_duration = (
                        len(frames) * chunk_duration
                    )

                    print("Voz detectada...")

                elif waiting_duration >= VAD_START_TIMEOUT:

                    print("No se ha detectado voz.")

                    return np.array([], dtype="float32")

            else:

                frames.append(audio)

                recording_duration += chunk_duration

                if speech:

                    silence_duration = 0

                else:

                    silence_duration += chunk_duration

                if silence_duration >= VAD_SILENCE_DURATION:

                    print("Fin de la intervención.")

                    break

                if recording_duration >= VAD_MAX_RECORD_DURATION:

                    print("Duración máxima alcanzada.")

                    break

    if not frames:

        return np.array([], dtype="float32")

    return np.concatenate(frames)
