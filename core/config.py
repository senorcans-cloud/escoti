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