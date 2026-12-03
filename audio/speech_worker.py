
import threading
import queue
import time
import sounddevice as sd

from core.config import (
    TTS_STREAMING_ENABLED,
    TTS_PREBUFFER_SECONDS
)

from audio.tts import (
    synthesize,
    synthesize_stream,
    sample_rate
)


class SpeechWorker:

    def __init__(self):

        self.text_queue = queue.Queue()
        self.audio_queue = queue.Queue()

        self.first_sentence = True

        self.synthesis_worker = threading.Thread(
            target=self._synthesis_loop,
            daemon=True
        )

        self.playback_worker = threading.Thread(
            target=self._playback_loop,
            daemon=True
        )

        self.synthesis_worker.start()
        self.playback_worker.start()

    def _synthesis_loop(self):

        while True:

            task = self.text_queue.get()

            try:

                if task is None:
                    break

                text, first = task

                if first and TTS_STREAMING_ENABLED:

                    for index, audio in enumerate(
                        synthesize_stream(text)
                    ):

                        delay = (
                            TTS_PREBUFFER_SECONDS
                            if index == 0 else 0
                        )

                        self.audio_queue.put(
                            (audio, delay)
                        )

                else:

                    audio = synthesize(text)

                    self.audio_queue.put((audio, 0))

            except Exception as error:

                print(f"\nError de síntesis: {error}")

            finally:

                self.text_queue.task_done()

    def _playback_loop(self):

        stream = None

        while True:

            task = self.audio_queue.get()

            try:

                if task is None:

                    if stream is not None:
                        stream.stop()
                        stream.close()

                    break

                audio, delay = task

                if audio is None:

                    if stream is not None:
                        stream.stop()
                        stream.close()
                        stream = None

                    continue

                if delay > 0:
                    time.sleep(delay)

                if stream is None:

                    stream = sd.OutputStream(
                        samplerate=sample_rate,
                        channels=1,
                        dtype="float32"
                    )

                    stream.start()

                stream.write(audio.reshape(-1, 1))

            except Exception as error:

                print(f"\nError de reproducción: {error}")

            finally:

                self.audio_queue.task_done()

    def add(self, text):

        if text.strip():

            self.text_queue.put(
                (text, self.first_sentence)
            )

            self.first_sentence = False

    def wait(self):

        self.text_queue.join()

        self.audio_queue.put((None, 0))

        self.audio_queue.join()

        self.first_sentence = True

    def stop(self):

        self.text_queue.put(None)
        self.synthesis_worker.join()

        self.audio_queue.put(None)
        self.playback_worker.join()
