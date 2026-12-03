
from core.config import TTS_MAX_CHARS


class SentenceBuffer:

    def __init__(self):

        self.buffer = ""
        self.max_chars = TTS_MAX_CHARS

    def add(self, chunk):

        self.buffer += chunk

        sentences = []

        while True:

            split_index = None

            # Find natural sentence endings
            for index, char in enumerate(
                self.buffer[:self.max_chars]
            ):

                if char in ".!?":

                    split_index = index + 1

                    break

            # Split excessively long sentences
            if split_index is None:

                if len(self.buffer) < self.max_chars:

                    break

                split_index = self.buffer.rfind(
                    " ", 0, self.max_chars
                )

                if split_index <= 0:

                    split_index = self.max_chars

            sentence = self.buffer[:split_index].strip()

            self.buffer = self.buffer[split_index:].lstrip()

            if sentence:

                sentences.append(sentence)

        return sentences

    def flush(self):

        remaining = self.buffer.strip()

        self.buffer = ""

        return remaining
