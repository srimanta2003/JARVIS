"""OpenAI integration and intent detection.

This module talks to OpenAI's Chat Completion / Responses API and provides
intent detection (command vs chat) so the assistant can switch modes.
"""
import os
import time
from typing import List, Dict, Any


DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")

SYSTEM_PROMPT = (
    "You are JARVIS, a polite, professional voice assistant. "
    "Provide short spoken replies (1-2 sentences) and fuller text replies when asked. "
    "When prompted with medical questions, provide general information only and always include a clear safety disclaimer. "
    "If the user asks to perform a system action (open website, play media, shutdown, list files), respond with an instruction token that the caller will handle, e.g., "
    "`COMMAND: ...` with structured command text. Otherwise respond normally as chat."
)


def _init_openai():
    try:
        import openai
    except Exception:
        raise EnvironmentError("OpenAI SDK is not installed. Install with 'pip install openai'.")

    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise EnvironmentError("OPENAI_API_KEY is not set in environment")
    openai.api_key = key
    return openai


def get_chat_response(user_text: str, history: List[Dict[str, str]] = None, max_retries: int = 3) -> str:
    """Send a chat completion request and return assistant text.

    `history` is a list of messages like [{'role': 'user', 'content': '...'}]
    """
    messages = [{'role': 'system', 'content': SYSTEM_PROMPT}]
    if history:
        messages.extend(history)
    messages.append({'role': 'user', 'content': user_text})

    try:
        openai = _init_openai()
    except EnvironmentError as e:
        return str(e)

    for attempt in range(1, max_retries + 1):
        try:
            resp = openai.ChatCompletion.create(model=DEFAULT_MODEL, messages=messages, temperature=0.5)
            text = resp['choices'][0]['message']['content'].strip()
            return text
        except Exception as e:
            wait = 2 ** attempt
            print(f"OpenAI request failed (attempt {attempt}): {e}. Retrying in {wait}s")
            time.sleep(wait)
    return "Sorry, I'm having trouble reaching the AI service right now. Please try again later."


def detect_intent(user_text: str) -> str:
    """Basic intent detection. Returns 'command' or 'chat'.

    This is deterministic and conservative; complex utterances are passed to the AI for final decision.
    """
    t = user_text.lower().strip()
    cmd_keywords = [
        'open', 'play', 'search', 'shutdown', 'restart', 'reboot', 'list', 'create', 'delete', 'remove',
        'weather', 'news', 'time', 'date', 'find', 'show', 'download', 'open website', 'open youtube'
    ]
    # If it starts with a clear command verb, consider it a command
    for k in cmd_keywords:
        if t.startswith(k) or k in t:
            return 'command'
    return 'chat'


if __name__ == "__main__":
    print(get_chat_response("Hello, who are you?"))
