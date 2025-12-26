"""Simple TTS wrapper around pyttsx3.

It keeps spoken replies short and strips emojis/special characters.
"""
import time
from utils import sanitize_for_speech, split_into_sentences

# Optional TTS backend
try:
    import pyttsx3
except Exception:
    pyttsx3 = None
    print("Optional package 'pyttsx3' not installed. Falling back to console output. Install with 'pip install pyttsx3'")

_engine = None


def _get_engine():
    global _engine
    if pyttsx3 is None:
        return None
    if _engine is None:
        _engine = pyttsx3.init()
        # set a moderate speaking rate
        rate = _engine.getProperty('rate')
        _engine.setProperty('rate', int(rate * 0.95))
    return _engine


def speak(text: str, short: bool = True) -> None:
    """Speak `text` using pyttsx3. If `short` is True, speak only the first couple sentences."""
    if not text:
        return
    text = sanitize_for_speech(text)
    to_speak = split_into_sentences(text, max_sentences=2) if short else text
    engine = _get_engine()
    if engine is None:
        # fallback: just print to console
        print("[SPEAK]:", to_speak)
        return
    engine.say(to_speak)
    engine.runAndWait()
    # give a short pause so audio devices settle
    time.sleep(0.2)


if __name__ == "__main__":
    speak("Hello. I am your assistant. Short and clear replies are my specialty.")
