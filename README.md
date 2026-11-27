# Nidhi AI Voice Dictation

A Windows-friendly personal voice dictation engine that turns speech into polished text wherever the cursor is active.

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776ab?logo=python)](https://www.python.org/) [![Groq Whisper](https://img.shields.io/badge/Groq-Whisper-F05a28)](https://groq.com/) [![OpenRouter](https://img.shields.io/badge/OpenRouter-LLM%20polishing-6366f1)](https://openrouter.ai/) [![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE.txt)

## Overview

Nidhi AI is built around a simple interaction: hold a hotkey, speak, release, and receive cleaned-up text at the current cursor position. It combines fast speech recognition with an LLM polishing step so rough dictation becomes readable text without interrupting the user's workflow.

## How it works

1. Press the configured hotkey.
2. Speak naturally.
3. Release the hotkey.
4. Transcribe audio with Groq Whisper.
5. Polish the transcript with an OpenRouter model.
6. Type the result into the active application.

The project also contains a Next.js web portal under [`web/`](web/) for the supporting interface.

## Highlights

- Global push-to-talk dictation workflow
- Groq Whisper speech-to-text integration
- Optional LLM cleanup for punctuation and readability
- Automatic typing into the active application
- Lightweight Python desktop core
- Web portal for supporting product experiences
- Windows installer configuration included

## Tech stack

- Python 3.10+
- `sounddevice` for microphone capture
- `pynput` for hotkeys and keyboard input
- Groq Whisper for transcription
- OpenRouter-compatible API for text polishing
- Next.js and TypeScript for the web portal
- Inno Setup for packaging

## Getting started

Create a virtual environment and install dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Set the required API keys in your local environment. Never commit API keys to the repository.

```powershell
$env:GROQ_API_KEY = "your-groq-key"
$env:OPENROUTER_API_KEY = "your-openrouter-key"
```

Run the desktop application:

```bash
python main.py
```

## Web portal

```bash
cd web
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

## Project structure

```text
main.py              Desktop dictation workflow
db.py                Local persistence helpers
create_icon.py       Application icon tooling
installer.iss        Windows installer definition
requirements.txt     Python dependencies
web/                 Next.js supporting portal
```

## Why this project matters

Nidhi AI demonstrates practical AI product engineering: low-latency audio handling, external model orchestration, keyboard automation, desktop packaging, and a focused user experience built around a real productivity problem.

## Status

Active portfolio project.

## License

MIT — see [LICENSE.txt](LICENSE.txt).
