from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
PERSONALITY_DIR = BASE_DIR / "personality"
SYSTEM_PROMPT_PATH = PERSONALITY_DIR / "system_prompt.txt"
# Ollama configuration
OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
OLLAMA_MODEL = "qwen3.5:9b"
OLLAMA_TIMEOUT = 120
OLLAMA_THINK = False
OLLAMA_STREAM = False

# Agent configuration
AGENT_NAME = "Escoti"
AGENT_LANGUAGE = "es"

# Audio configuration
SAMPLE_RATE = 16000
AUDIO_CHANNELS = 1
RECORD_DURATION = 5

# Speech-to-Text configuration
WHISPER_MODEL = "small"
WHISPER_DEVICE = "cpu"
WHISPER_COMPUTE_TYPE = "int8"
WHISPER_LANGUAGE = "es"

# Text-to-Speech configuration
TTS_MODEL = "tts_models/multilingual/multi-dataset/xtts_v2"
TTS_DEVICE = "cpu"
TTS_LANGUAGE = "es"
TTS_SPEAKER = "escoti"

VOICES_DIR = BASE_DIR / "voices"
VOICE_REFERENCE = VOICES_DIR / "escoti_reference.wav"
VOICE_CACHE_DIR = VOICES_DIR / "cache"

# Agent voice settings
VOICE_ENABLED = True

# Sentence buffering configuration
TTS_MAX_CHARS = 200

# TTS performance configuration
TTS_CPU_THREADS = 4
TTS_INTEROP_THREADS = 1

# Audio streaming configuration
TTS_STREAMING_ENABLED = False
TTS_STREAM_CHUNK_SIZE = 50

TTS_PREBUFFER_SECONDS = 0.5

# Voice Activity Detection

VAD_THRESHOLD = 0.35
VAD_CHUNK_SIZE = 512
VAD_SILENCE_DURATION = 1.8
VAD_MAX_RECORD_DURATION = 60
VAD_START_TIMEOUT = 10
VAD_PREBUFFER_SECONDS = 0.5