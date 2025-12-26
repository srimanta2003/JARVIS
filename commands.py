"""Implementation of supported commands: time/date, weather, news, open websites, play media, file ops, system actions."""
import os
import webbrowser
import datetime
import requests
from typing import Optional, List
from utils import safe_run_command, confirm_action


def time_and_date() -> str:
    now = datetime.datetime.now()
    return now.strftime("It is %I:%M %p on %A, %B %d, %Y.")


def get_weather(location: str, unit: str = 'metric') -> str:
    key = os.getenv('OPENWEATHER_API_KEY')
    if not key:
        return "Weather service is not configured. Set OPENWEATHER_API_KEY to enable weather queries."
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={location}&units={unit}&appid={key}"
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        data = r.json()
        desc = data['weather'][0]['description']
        temp = data['main']['temp']
        return f"Current weather in {location}: {desc}, {temp} degrees." 
    except Exception as e:
        return f"Could not fetch weather: {e}"


def get_news(top_n: int = 5) -> List[str]:
    key = os.getenv('NEWS_API_KEY')
    if not key:
        return ["News API not configured. Set NEWS_API_KEY to fetch headlines."]
    try:
        url = f"https://newsapi.org/v2/top-headlines?language=en&pageSize={top_n}&apiKey={key}"
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        items = r.json().get('articles', [])
        headlines = [f"{i+1}. {a['title']}" for i, a in enumerate(items[:top_n])]
        return headlines
    except Exception as e:
        return [f"Could not fetch news: {e}"]


def open_website(name_or_url: str) -> str:
    # simple mapping
    mapping = {
        'google': 'https://www.google.com',
        'youtube': 'https://www.youtube.com',
        'gmail': 'https://mail.google.com',
        'github': 'https://github.com',
    }
    url = name_or_url
    if name_or_url.lower() in mapping:
        url = mapping[name_or_url.lower()]
    elif not (name_or_url.startswith('http://') or name_or_url.startswith('https://')):
        url = 'https://www.google.com/search?q=' + name_or_url.replace(' ', '+')
    try:
        webbrowser.open(url)
        return f"Opening {url}"
    except Exception as e:
        return f"Failed to open site: {e}"


def play_youtube(query: str) -> str:
    # open a youtube search for the query
    q = query.replace(' ', '+')
    url = f"https://www.youtube.com/results?search_query={q}"
    webbrowser.open(url)
    return f"Searching YouTube for {query}."


def list_files(path: str = '.') -> List[str]:
    try:
        items = os.listdir(path)
        return items
    except Exception as e:
        return [f"Error listing files: {e}"]


def open_file(path: str) -> str:
    if not os.path.exists(path):
        return "Path does not exist."
    try:
        webbrowser.open('file://' + os.path.abspath(path))
        return f"Opening {path}"
    except Exception as e:
        return f"Error opening file: {e}"


def shutdown_system(force: bool = False) -> str:
    confirmed = force or confirm_action("Are you sure you want to shutdown the system?")
    if not confirmed:
        return "Shutdown cancelled."
    # For safety, only support Linux here; require sudo privileges
    rc, out, err = safe_run_command('sudo shutdown -h now', shell=True)
    if rc == 0:
        return "Shutdown initiated."
    return f"Shutdown command failed: {err}"


def restart_system(force: bool = False) -> str:
    confirmed = force or confirm_action("Are you sure you want to restart the system?")
    if not confirmed:
        return "Restart cancelled."
    rc, out, err = safe_run_command('sudo reboot', shell=True)
    if rc == 0:
        return "Restart initiated."
    return f"Restart command failed: {err}"


def emergency_numbers(country_code: str = 'US') -> dict:
    numbers = {
        'US': {'police': '911', 'ambulance': '911', 'fire': '911'},
        'IN': {'police': '100', 'ambulance': '102', 'fire': '101'},
        'UK': {'police': '999', 'ambulance': '999', 'fire': '999'},
    }
    return numbers.get(country_code.upper(), numbers['US'])


if __name__ == "__main__":
    print(time_and_date())
    print(get_weather('London'))
    print(play_youtube('lofi beats'))
