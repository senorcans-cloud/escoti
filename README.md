
# ESCOTI

### Your computer. Your intelligence. Your freedom.

![Version](https://img.shields.io/badge/version-0.3.0-blue)
![Python](https://img.shields.io/badge/Python-3.13-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey)
![AI](https://img.shields.io/badge/AI-Local-orange)
![Status](https://img.shields.io/badge/status-active_development-yellow)

## About

ESCOTI is an open-source, local-first AI personal assistant
designed to evolve from a conversational intelligence into
an autonomous desktop agent.

Inspired by the intellectual independence, critical thinking
and philosophical curiosity of Antonio Escohotado, ESCOTI
aims to combine practical assistance, technical competence
and a distinctive personality.

The project is built around a simple principle:

> Artificial intelligence should extend human autonomy,
> not replace it.

ESCOTI is designed to run locally, without relying on
external AI APIs or cloud-based inference.

## Core Principles

- Privacy by design.
- Local-first architecture.
- Intellectual independence.
- Human control and transparency.
- Modular and extensible software.
- Freedom from unnecessary cloud dependencies.
- Practical intelligence over superficial conversation.

## Current Features

### Local Intelligence

- Local LLM inference through Ollama.
- Qwen 3.5 9B as the primary language model.
- GPU-accelerated inference on compatible hardware.
- Real-time text streaming.
- Customizable system prompt and personality.
- Conversation history within the active session.

### Voice Interaction

- Local speech recognition using Faster Whisper.
- Personalized voice synthesis using XTTS v2.
- Voice conditioning cache.
- Automatic voice activity detection using Silero VAD.
- Dynamic recording duration.
- Automatic end-of-speech detection.
- Text and voice interaction.

### Performance

- Concurrent text generation and speech synthesis.
- Independent text and audio queues.
- CPU thread optimization.
- Sentence buffering.
- Model preloading.
- Continuous audio output.
- Experimental native TTS streaming.

## Architecture

```mermaid
flowchart TD
    A[Microphone] --> B[Silero VAD]
    B --> C[Faster Whisper]
    D[Text Input] --> E[Conversation Engine]
    C --> E
    F[System Prompt] --> E
    E --> G[Ollama - Qwen 3.5]
    G --> H[Text Streaming]
    H --> I[Sentence Buffer]
    I --> J[Text Queue]
    J --> K[XTTS v2]
    K --> L[Audio Queue]
    L --> M[Audio Output]
    H --> N[Terminal Output]
```

ESCOTI uses a modular architecture that separates
language processing, speech recognition, voice synthesis
and audio playback.

This allows individual components to be optimized
or replaced independently.

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python 3.13 |
| LLM runtime | Ollama |
| Language model | Qwen 3.5 9B |
| Speech recognition | Faster Whisper |
| Voice synthesis | Coqui XTTS v2 |
| Voice activity detection | Silero VAD |
| Machine learning | PyTorch |
| VAD inference runtime | ONNX Runtime |
| Audio processing | NumPy |
| Audio input/output | SoundDevice |
| Audio compatibility | FFmpeg |
| Concurrency | Threading and Queue |
| Version control | Git |

## Project Structure

```text
escoti/
│
├── audio/
│   ├── __init__.py
│   ├── microphone.py
│   ├── sentence_buffer.py
│   ├── speech_worker.py
│   ├── stt.py
│   ├── tts.py
│   └── vad.py
│
├── core/
│   ├── __init__.py
│   ├── config.py
│   ├── ollama_client.py
│   └── windows_audio.py
│
├── personality/
│   └── system_prompt.txt
│
├── voices/              # Local and private
├── data/                # Reserved for local data
│
├── main.py
├── requirements.txt
├── README.md
├── LICENSE
└── .gitignore
```

Development and benchmarking scripts are also included
throughout the repository.

## Getting Started

> ESCOTI is currently under active development.
> Installation is experimental and has primarily been
> tested on Windows.

### Prerequisites

- Windows
- Python 3.13
- Git
- Ollama
- FFmpeg Shared
- Microphone and audio output device
- Sufficient memory for local AI models

### Clone the Repository

```powershell
git clone https://github.com/senorcans-cloud/escoti.git
cd escoti
```

### Create a Virtual Environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

The dependency configuration is currently based on
the development environment.

Platform-specific PyTorch builds may require installation
from the official PyTorch package index.

### Install the Language Model

Install Ollama and download the configured model:

```powershell
ollama pull qwen3.5:9b
```

### Install FFmpeg Shared

```powershell
winget install --id Gyan.FFmpeg.Shared -e
```

ESCOTI currently includes a Windows-specific utility
for locating FFmpeg Shared libraries installed through
WinGet.

### Speech Recognition Model

The Faster Whisper Small model must be available in
the local model cache before starting the application.

### Configure the Voice

To use personalized voice synthesis, provide an audio
reference that you are authorized to use.

Place the reference file at:

```text
voices/escoti_reference.wav
```

Personal voice samples and generated voice conditioning
files are intentionally excluded from version control.

### Run ESCOTI

```powershell
python main.py
```

- Press Enter to speak.
- Type a message to interact using text.
- Type `exit` to close the application.

## Configuration

The main configuration file is:

```text
core/config.py
```

It centralizes settings for:

- Language model.
- Ollama connection.
- Speech recognition.
- Voice synthesis.
- Audio streaming.
- Voice activity detection.
- CPU thread allocation.
- Voice reference and cache.

The assistant's personality can be customized in:

```text
personality/system_prompt.txt
```

## Development Environment

ESCOTI is currently being developed and tested on:

| Hardware | Specification |
|---|---|
| Processor | Intel Core Ultra 7 258V |
| Graphics | Intel Arc 140V |
| Memory | 32 GB |
| NPU | Intel AI Boost |
| Operating system | Windows |

The current architecture uses GPU acceleration for
language model inference and CPU inference for speech
recognition and voice synthesis.

NPU acceleration is not currently implemented.

## Performance Benchmarks

Preliminary XTTS v2 CPU benchmarks:

| CPU Threads | Real-Time Factor |
|---|---:|
| 2 | 1.60 |
| 4 | 1.12 |
| 6 | 1.26 |
| 8 | 1.29 |

A lower Real-Time Factor indicates faster audio synthesis
relative to the duration of the generated audio.

Four CPU threads currently provide the best measured
performance among the tested configurations.

Native audio streaming has also been successfully tested,
but remains experimental and disabled by default due
to intermittent audio interruptions.

Results are hardware-specific and do not represent
guaranteed performance on other systems.

## Roadmap

### v0.1.0 — The Brain

- [x] Local language model
- [x] Ollama integration
- [x] Python project architecture
- [x] Conversation engine

### v0.2.0 — The Character

- [x] Custom personality
- [x] System prompt management
- [x] Critical reasoning-oriented behavior

### v0.3.0 — The Voice

- [x] Speech-to-Text
- [x] Personalized Text-to-Speech
- [x] Voice conditioning cache
- [x] Concurrent audio processing
- [x] Text and audio queues
- [x] Voice Activity Detection
- [x] CPU performance optimization

### v0.4.0 — The Presence

- [ ] Wake word detection
- [ ] Continuous conversation
- [ ] Session management
- [ ] Voice interruption (barge-in)
- [ ] Low-resource idle mode

### Future Development

- [ ] Tool calling
- [ ] Desktop automation
- [ ] Permission and security system
- [ ] Persistent memory
- [ ] Retrieval-Augmented Generation (RAG)
- [ ] Personal document integration
- [ ] Model Context Protocol (MCP)
- [ ] Graphical user interface
- [ ] System tray integration
- [ ] Automatic Windows startup
- [ ] Model routing
- [ ] Intel GPU and NPU acceleration
- [ ] Advanced resource management
- [ ] Advanced latency optimization

## Privacy and Security

ESCOTI is designed to process conversations and voice
data locally.

Personal audio samples, voice conditioning caches,
credentials and private data should never be committed
to the public repository.

Future automation capabilities will include explicit
permission boundaries and user-controlled execution.

## License

ESCOTI's source code is released under the MIT License.

Third-party models, libraries and dependencies remain
subject to their respective licenses.

In particular, the XTTS v2 model is distributed under
the Coqui Public Model License (CPML), which imposes
separate usage restrictions.

The MIT license of this repository does not override
third-party model licenses.

## Disclaimer

ESCOTI is an independent software project inspired by
the intellectual philosophy of Antonio Escohotado.

It is not affiliated with, endorsed by, or intended
to impersonate Antonio Escohotado or his estate.

## Project Status

Active development — Version 0.3.0

ESCOTI is currently a functional local conversational
assistant with personalized voice interaction.

The long-term objective is to build a private,
extensible and user-controlled desktop AI agent.

---

**ESCOTI — Intelligence in the service of freedom.**
