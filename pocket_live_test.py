import time
import queue
import threading

import torch
import numpy as np
import sounddevice as sd

from pocket_tts import TTSModel


torch.set_num_threads(4)
torch.set_num_interop_threads(1)

print("Cargando Pocket TTS...")

model = TTSModel.load_model(language="spanish")

voice_state = model.get_state_for_audio_prompt(
    "voices/escoti_reference.wav"
)

print("Calentando el modelo...")

model.generate_audio(
    voice_state,
    "Hola, amigo mío."
)

PREBUFFER_SECONDS = 0.24

while True:

    text = input("\nTexto: ").strip()

    if text.lower() == "exit":
        break

    if not text:
        continue

    audio_queue = queue.Queue()
    errors = []

    def generate():

        try:

            for chunk in model.generate_audio_stream(
                voice_state,
                text
            ):

                audio = (
                    chunk.detach()
                    .cpu()
                    .numpy()
                    .astype("float32")
                    .flatten()
                )

                if audio.size:
                    audio_queue.put(audio)

        except Exception as error:

            errors.append(error)

        finally:

            audio_queue.put(None)

    start = time.perf_counter()

    worker = threading.Thread(target=generate)
    worker.start()

    pending = []
    samples = 0
    finished = False
    underflows = 0

    # Initial audio buffer

    while samples < model.sample_rate * PREBUFFER_SECONDS:

        audio = audio_queue.get()

        if audio is None:

            finished = True
            break

        pending.append(audio)
        samples += len(audio)

    if pending:

        with sd.OutputStream(
            samplerate=model.sample_rate,
            channels=1,
            dtype="float32"
        ) as stream:

            print(
                f"Inicio de reproducción: "
                f"{time.perf_counter() - start:.3f} s"
            )

            initial_audio = np.concatenate(pending)

            underflows += int(
                stream.write(initial_audio.reshape(-1, 1))
            )

            while not finished:

                audio = audio_queue.get()

                if audio is None:
                    break

                underflows += int(
                    stream.write(audio.reshape(-1, 1))
                )

    worker.join()

    if errors:

        print(f"Error de síntesis: {errors[0]}")
        continue

    print(
        f"Tiempo total: "
        f"{time.perf_counter() - start:.2f} s"
    )

    print(f"Audio underflows: {underflows}")
    