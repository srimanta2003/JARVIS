"""A non-interactive demo to test core features without microphone/TTS interaction.

Run with: python3 demo.py

It will:
- Print the time and date
- Try weather (if OPENWEATHER_API_KEY set)
- Try fetching news (if NEWS_API_KEY set)
- If OPENAI_API_KEY set, query the AI for a short chat response
"""
import os
from commands import time_and_date, get_weather, get_news
from ai_brain import get_chat_response

print('--- JARVIS Demo (typed) ---')
print('\nTime:', time_and_date())

city = 'London'
print(f'\nWeather in {city}:', get_weather(city))

print('\nTop headlines:')
for h in get_news(3):
    print('-', h)

if os.getenv('OPENAI_API_KEY'):
    print('\nAI sample:')
    resp = get_chat_response('Explain Newton\'s first law in simple terms.')
    print(resp)
else:
    print('\nOPENAI_API_KEY not set; skipping AI demo. Set the key and re-run to test AI.')
