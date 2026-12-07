
import threading
import queue

import sounddevice as sd

from audio.tts import synthesize, sample_rate


class SpeechWorker:

    def __init__(self):

        self.text_queue = queue.Queue()
        self.audio_queue = queue.Queue()

        self.cancel_event = threading.Event()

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

            text = self.text_queue.get()

            try:

                if text is None:
                    break

                if self.cancel_event.is_set():
                    continue

                audio = synthesize(text)

                if not self.cancel_event.is_set():
                    self.audio_queue.put(audio)

            except Exception as error:

                print(f"\nError de síntesis: {error}")

            finally:

                self.text_queue.task_done()

    def _playback_loop(self):

        while True:

            audio = self.audio_queue.get()

            try:

                if audio is None:
                    break

                if self.cancel_event.is_set():
                    continue

                with sd.OutputStream(
                    samplerate=sample_rate,
                    channels=1,
                    dtype="float32"
                ) as stream:

                    block_size = int(sample_rate * 0.05)

                    for start in range(
                        0, len(audio), block_size
                    ):

                        if self.cancel_event.is_set():

                            stream.abort()
                            break

                        block = audio[
                            start:start + block_size
                        ]

                        stream.write(
                            block.reshape(-1, 1)
                        )

            except Exception as error:

                print(f"\nError de reproducción: {error}")

            finally:

                self.audio_queue.task_done()

    def add(self, text):

        if text.strip() and not self.cancel_event.is_set():

            self.text_queue.put(text)

    def cancel(self):

        self.cancel_event.set()

    def reset(self):

        self.wait()

        self.cancel_event.clear()

    def wait(self):

        self.text_queue.join()
        self.audio_queue.join()

    def stop(self):

        self.cancel()

        self.text_queue.put(None)
        self.synthesis_worker.join()

        self.audio_queue.put(None)
        self.playback_worker.join()
