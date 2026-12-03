from audio.microphone import record_audio
from audio.stt import transcribe

audio = record_audio()

text = transcribe(audio)

print(f"Tú: {text}")