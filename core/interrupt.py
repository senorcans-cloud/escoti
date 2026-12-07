
import msvcrt
import threading

from audio.voice_interrupt import monitor_voice


VOICE_INTERRUPT_ENABLED = False


class InterruptMonitor:

    def __init__(self, on_interrupt=None):

        self.cancelled = threading.Event()
        self.finished = threading.Event()

        self.lock = threading.Lock()

        self.on_interrupt = on_interrupt

        self.worker = None
        self.voice_worker = None

    def start(self):

        self.cancelled.clear()
        self.finished.clear()

        self.worker = threading.Thread(
            target=self._monitor_keyboard,
            daemon=True
        )

        self.worker.start()

        if VOICE_INTERRUPT_ENABLED:

            self.voice_worker = threading.Thread(
                target=self._monitor_voice,
                daemon=True
            )

            self.voice_worker.start()

    def _interrupt(self, source):

        with self.lock:

            if self.cancelled.is_set():
                return

            if self.finished.is_set():
                return

            self.cancelled.set()
            self.finished.set()

            if self.on_interrupt is not None:

                self.on_interrupt()

            print(f"\n[INTERRUPTED - {source}]")

    def _monitor_keyboard(self):

        while not self.finished.is_set():

            if msvcrt.kbhit():

                key = msvcrt.getwch()

                if key == "\x1b":

                    self._interrupt("KEYBOARD")

                    return

            self.finished.wait(0.05)

    def _monitor_voice(self):

        try:

            monitor_voice(
                self.finished,
                lambda: self._interrupt("VOICE")
            )

        except Exception as error:

            print(
                f"\nError en Voice Barge-in: {error}"
            )

    def is_cancelled(self):

        return self.cancelled.is_set()

    def stop(self):

        with self.lock:

            self.finished.set()

        if self.worker is not None:

            self.worker.join()

        if self.voice_worker is not None:

            self.voice_worker.join()
