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