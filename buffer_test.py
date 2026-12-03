
from audio.sentence_buffer import SentenceBuffer

buffer = SentenceBuffer()

chunks = [
    "Hola",
    ", amigo",
    " mío.",
    " ¿Cómo",
    " estás",
    " hoy?",
    " Espero",
    " que bien"
]

for chunk in chunks:

    print(f"Fragmento recibido: {chunk}")

    sentences = buffer.add(chunk)

    for sentence in sentences:

        print(f"Frase completa: {sentence}")

remaining = buffer.flush()

if remaining:

    print(f"Texto restante: {remaining}")
