"""Record from microphone and transcribe using OpenAI's Whisper (or local fallback).

This module records a short WAV clip and sends it to OpenAI for transcription.
"""
import os
import tempfile
from typing import Optional
import time

# Optional dependencies (wrapped so module can be imported even if deps are missing)
try:
    import sounddevice as sd
    import soundfile as sf
except Exception:
    sd = None
    sf = None
    print("Optional packages 'sounddevice' and/or 'soundfile' not available. Microphone recording disabled. Install them with 'pip install sounddevice soundfile'.")


def record_audio(duration: int = 6, fs: int = 16000, channels: int = 1) -> str:
    """Record audio from the default microphone and save to a temporary WAV file.

    Returns path to the WAV file.
    """
    if sd is None or sf is None:
        raise RuntimeError("Missing packages 'sounddevice' and/or 'soundfile'. Install them to enable microphone recording: pip install sounddevice soundfile")

    data = sd.rec(int(duration * fs), samplerate=fs, channels=channels)
    print(f"Recording for {duration} seconds...")
    sd.wait()
    fd, path = tempfile.mkstemp(prefix="jarvis-record-", suffix=".wav")
    os.close(fd)
    sf.write(path, data, fs)
    return path


def transcribe_with_openai(wav_path: str, model: str = "whisper-1") -> Optional[str]:
    """Transcribe file using OpenAI Whisper endpoint.

    Supports both the newer openai client (>=1.0.0) and older interfaces.
    Tries the modern `OpenAI().audio.transcriptions.create(...)` first when
    available; otherwise falls back to the legacy `openai.Audio.transcribe`.
    Returns the transcribed text or None on failure.
    """
    try:
        import openai
    except Exception:
        print("OpenAI SDK not installed. Install 'openai' to enable transcription.")
        return None

    key = os.getenv("OPENAI_API_KEY")
    if not key:
        print("OPENAI_API_KEY not set. Cannot transcribe with OpenAI.")
        return None

    # Set api key for older-style clients too
    try:
        openai.api_key = key
    except Exception:
        pass

    # Try new-style client if available: from openai import OpenAI; client = OpenAI()
    try:
        from openai import OpenAI as OpenAIClient  # type: ignore
        client = OpenAIClient()
        # Check for the modern transcriptions API
        if hasattr(client, 'audio') and hasattr(client.audio, 'transcriptions'):
            try:
                with open(wav_path, "rb") as f:
                    resp = client.audio.transcriptions.create(model=model, file=f)
                # resp may expose .text or be a dict
                text = getattr(resp, 'text', None) or (resp.get('text') if isinstance(resp, dict) else None)
                if text:
                    return text
            except Exception as e:
                print(f"OpenAI new-client transcription failed (will try fallback): {e}")
    except Exception:
        # new client not available; continue to try legacy API
        pass

    # Legacy fallback for older openai versions
    try:
        with open(wav_path, "rb") as f:
            resp = openai.Audio.transcribe(model, f)
            text = resp.get("text") if isinstance(resp, dict) else str(resp)
            return text
    except Exception as e:
        print(f"OpenAI transcription error (no supported client): {e}")
        return None


def transcribe_with_speechrecognition(wav_path: str) -> Optional[str]:
    """Transcribe WAV using SpeechRecognition (Google Web Speech API).

    This is a local fallback that does not require an OpenAI key. It uses the
    public Google Web Speech API via the SpeechRecognition package (no key for
    short utterances)."""
    try:
        import speech_recognition as sr
    except Exception:
        print("SpeechRecognition package not installed. Install with 'pip install SpeechRecognition'")
        return None

    r = sr.Recognizer()
    try:
        with sr.AudioFile(wav_path) as source:
            audio = r.record(source)
        # Use Google's free web API for transcription (subject to limits)
        text = r.recognize_google(audio)
        return text
    except Exception as e:
        print(f"SpeechRecognition error: {e}")
        return None


def transcribe_with_speech_recognition(wav_path: str) -> Optional[str]:
    """Fallback transcription using SpeechRecognition + Google Web Speech API (no key required).

    This uses the recorded WAV file and will call Google's free recognizer endpoint.
    It requires the `SpeechRecognition` package (installed in requirements).
    Returns text or None on failure.
    """
    try:
        import speech_recognition as sr
    except Exception:
        print("SpeechRecognition not installed. Install with 'pip install SpeechRecognition' to enable fallback STT.")
        return None

    r = sr.Recognizer()
    try:
        with sr.AudioFile(wav_path) as source:
            audio = r.record(source)
        text = r.recognize_google(audio)
        return text
    except Exception as e:
        print(f"SpeechRecognition error: {e}")
        return None


def listen(duration: int = 6) -> Optional[str]:
    """High-level helper: record and transcribe, return text or None.

    Tries OpenAI Whisper first; if not available, falls back to SpeechRecognition (Google Web Speech API).
    """
    wav = record_audio(duration=duration)
    try:
        txt = transcribe_with_openai(wav)
        if txt:
            return txt
        # fallback
        txt = transcribe_with_speech_recognition(wav)
        return txt
    finally:
        try:
            os.remove(wav)
        except Exception:
            pass


if __name__ == "__main__":
    txt = listen(5)
    print("You said:", txt)
