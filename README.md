# JARVIS-like Python Voice Assistant

Short overview

This project is a small, modular JARVIS-like voice assistant that uses the OpenAI API for natural language understanding and conversation, and local/system tools for speech input/output and system tasks.

## Features
- Microphone input -> speech-to-text using OpenAI Whisper or packaged transcription
- Natural conversation and intent processing via OpenAI Chat Completion API
- Text-to-speech output (pyttsx3 by default)
- Command mode for system tasks (open websites, play media, file operations, time/date, weather, news)
- Safety: medical responses include a disclaimer; shutdown requires confirmation

## Project layout
- `main.py` (entry point)
- `speech_to_text.py` (microphone capture + OpenAI transcription)
- `text_to_speech.py` (TTS wrapper)
- `ai_brain.py` (OpenAI logic & intent detection)
- `commands.py` (supported system commands)
- `utils.py` (helpers)

## Requirements
Install dependencies:

```bash
python3 -m pip install -r requirements.txt
```

You will also need `ffmpeg` (for optional audio handling) on Linux:

```bash
sudo apt update && sudo apt install ffmpeg
```

## Environment variables
Create a `.env` file or export the variables in your shell. Required:

- `OPENAI_API_KEY` — your OpenAI API key (do NOT hard-code this or commit it)
- `OPENAI_MODEL` — optional, default `gpt-3.5-turbo`
- `OPENWEATHER_API_KEY` — optional: for `weather` command
- `NEWS_API_KEY` — optional: for `news` command

Example (.env):
```
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-3.5-turbo
OPENWEATHER_API_KEY=...
NEWS_API_KEY=...
```

**Never share your API keys.**

## Run
Start the assistant:

```bash
python3 main.py
```

By default the assistant listens for a short clip (6 seconds). If microphone isn't available you can type commands.

---

## Ubuntu setup & quick test (added)
If you are on Ubuntu, run these system installs to ensure audio and TTS work correctly:

```bash
sudo apt update
sudo apt install -y ffmpeg espeak portaudio19-dev libsndfile1 libportaudio2 build-essential python3-venv python3-dev libasound2-dev libffi-dev
```

Create and activate a virtual environment, then install the Python requirements:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

### Environment variables
Create a `.env` file or export the following before running:

```bash
export OPENAI_API_KEY=sk-...      # required for chat mode
export OPENAI_MODEL=gpt-3.5-turbo # optional
export OPENWEATHER_API_KEY=...    # optional, weather command
export NEWS_API_KEY=...           # optional, news command
```

Alternatively copy `.env.example` to `.env` and fill in the keys.

### Demo & troubleshooting
- Run a typed demo (no mic needed):

```bash
python3 main.py --mode text
```

- If `OPENAI_API_KEY` is not set, chat requests will reply: `OPENAI_API_KEY is not set in environment` — set the variable to enable chat capability.
- If your microphone/TTS is not working: ensure `sounddevice` and `soundfile` are installed (`pip install sounddevice soundfile`) and that your user has permission to access the audio device.
- For shutdown/restart commands the script will prompt for confirmation and uses `sudo shutdown` or `sudo reboot` (you will need appropriate privileges).

### Sample commands
- "What time is it?"
- "What's the weather in London?"
- "Open YouTube and search for lo-fi music"
- "Play music"
- "List files in Documents"
- "Shutdown the system" (will ask for confirmation)
- "Tell me about migraine symptoms" (will include a medical safety disclaimer)

---

If you'd like, I can now run `main.py --mode text` and demonstrate a short sample session here, or attempt a voice demo if your microphone is ready.
## Sample voice/text commands
- "What time is it?"
- "What's the weather in London?"
- "Open YouTube and search for lo-fi music"
- "Play music"
- "List files in Documents"
- "Shutdown the system" (will ask for confirmation)
- "Tell me about COVID-19 symptoms" (will include a medical safety disclaimer)

## Future upgrades
- Add wake-word detection
- Persistent user profile / memory
- Use streaming transcription for lower latency
- Add multi-language TTS and ASR support
- GUI with quick-access buttons

---

If you want, I can now run quick smoke tests on the implementation and provide usage examples.