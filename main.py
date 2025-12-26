"""Entry point for the JARVIS-like assistant.

Usage: python3 main.py

The assistant listens for short microphone input (6s default). If you prefer typing, enter 'type:' followed by your message.
"""
import time
import argparse
from speech_to_text import listen
from text_to_speech import speak
from ai_brain import detect_intent, get_chat_response
import commands
from utils import sanitize_for_speech


def handle_command(text: str):
    t = text.lower()
    # simple dispatcher
    if 'time' in t or 'date' in t:
        resp = commands.time_and_date()
    elif 'weather' in t:
        # parse city
        parts = t.split('in')
        city = parts[-1].strip() if len(parts) > 1 else 'your location'
        resp = commands.get_weather(city)
    elif 'news' in t:
        headlines = commands.get_news(5)
        resp = '\n'.join(headlines)
    elif t.startswith('open '):
        target = text.split(' ', 1)[1]
        resp = commands.open_website(target)
    elif t.startswith('play '):
        target = text.split(' ', 1)[1]
        resp = commands.play_youtube(target)
    elif 'list files' in t or 'list' in t and 'files' in t:
        resp = '\n'.join(commands.list_files('.'))
    elif 'shutdown' in t:
        resp = commands.shutdown_system()
    elif 'restart' in t or 'reboot' in t:
        resp = commands.restart_system()
    elif 'emergency' in t or 'helpline' in t:
        resp = str(commands.emergency_numbers())
    else:
        # fallback: ask AI for how to perform this
        resp = get_chat_response(text)
    return resp


def main_loop(mode: str = 'voice'):
    print(f"JARVIS starting in {mode} mode. Say something (voice) or type messages.")
    while True:
        try:
            if mode == 'voice':
                txt = listen(6)
                if not txt:
                    # fallback to typed input
                    raw = input("(Mic empty) Type your message (or 'quit'): ")
                    if raw.strip().lower() in ('quit', 'exit'):
                        print("Goodbye.")
                        break
                    if raw.lower().startswith('type:'):
                        txt = raw.split(':', 1)[1].strip()
                    else:
                        txt = raw
            else:  # text mode
                raw = input("Type your message (or 'quit'): ")
                if raw.strip().lower() in ('quit', 'exit'):
                    print("Goodbye.")
                    break
                txt = raw

            print("User:", txt)
            if txt.lower() in ('quit', 'exit', 'goodbye'):
                print("Goodbye.")
                break

            intent = detect_intent(txt)
            if intent == 'command':
                resp = handle_command(txt)
                # command responses should be short for speech
                speak(sanitize_for_speech(str(resp)), short=True)
                print(resp)
            else:
                # chat via OpenAI
                resp = get_chat_response(txt)
                speak(resp, short=True)
                print('Assistant:', resp)
        except KeyboardInterrupt:
            print('\nInterrupted. Exiting.')
            break
        except Exception as e:
            print('Error in main loop:', e)
            time.sleep(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', choices=['voice', 'text'], default='voice', help='Run in voice or text mode')
    args = parser.parse_args()
    main_loop(mode=args.mode)
