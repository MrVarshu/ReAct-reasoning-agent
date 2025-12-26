import requests
import os
from dotenv import load_dotenv
load_dotenv()

# Test OpenWeatherMap API
resp = requests.get('https://api.openweathermap.org/data/2.5/weather', params={'q':'London','appid': os.getenv('OPENWEATHER_API_KEY')})
print(resp.status_code)

# Test DuckDuckGo instant answer
resp = requests.get('https://api.duckduckgo.com/', params={'q':'OpenAI','format':'json'})
print(resp.status_code)

