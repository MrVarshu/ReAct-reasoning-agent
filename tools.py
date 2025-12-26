"""
DuckDuckGo search + OpenWeatherMap weather tool.
- duckduckgo_search(query, max_results=5) -> list of {title, snippet, url}
- openweather_get_weather(city) -> {location, temperature_c, conditions, humidity}
- get_weather_mock(city) -> fallback mock data
"""

from typing import List, Dict, Any
import requests
from utils import getenv

# Try ddgs or duckduckgo_search
_try_ddgs = None
try:
    import ddgs as _try_ddgs
except Exception:
    try:
        from duckduckgo_search import DDGS as _try_ddgs
    except Exception:
        _try_ddgs = None

HTTP_TIMEOUT = int(getenv("HTTP_TIMEOUT", "15"))

def duckduckgo_search(query: str, max_results: int = 3) -> List[Dict[str, str]]:
    results = []
    try:
        # Using ddgs or duckduckgo_search's DDGS class
        if _try_ddgs is not None:
            DDGS = getattr(_try_ddgs, "DDGS", _try_ddgs)
            with DDGS() as ddgs:
                for r in ddgs.text(query, max_results=max_results):
                    results.append({
                        "title": r.get("title") or r.get("text") or "",
                        "snippet": r.get("body") or r.get("snippet") or "",
                        "url": r.get("href") or r.get("url") or ""
                    })
            if results:
                return results
    except Exception as e:
        print(f"⚠️ DuckDuckGo search failed: {e}")

    # Fallback: Instant Answer API
    try:
        resp = requests.get("https://api.duckduckgo.com/",
                            params={"q": query, "format": "json", "no_redirect": 1, "no_html": 1},
                            timeout=HTTP_TIMEOUT)
        resp.raise_for_status()
        js = resp.json()
        abstract = js.get("AbstractText")
        if abstract:
            results.append({
                "title": f"Instant answer for {query}",
                "snippet": abstract,
                "url": js.get("AbstractURL")
            })
        for rt in js.get("RelatedTopics", [])[:max_results]:
            if isinstance(rt, dict):
                text = rt.get("Text") or ""
                first_url = rt.get("FirstURL") or ""
                results.append({
                    "title": (text.split(" - ")[0])[:80],
                    "snippet": text,
                    "url": first_url
                })
        return results[:max_results]
    except Exception as e:
        print(f"⚠️ Instant Answer API failed: {e}")
        return results

# ---------------- OpenWeatherMap weather tool ----------------
def openweather_get_weather(city: str) -> Dict[str, Any]:
    """
    Query OpenWeatherMap Current Weather API.
    Requires OPENWEATHER_API_KEY in environment.
    Returns: {location, temperature_c, conditions, humidity}
    """
    api_key = getenv("OPENWEATHER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENWEATHER_API_KEY not set in environment (.env).")

    base = "https://api.openweathermap.org/data/2.5/weather"
    params = {"q": city, "appid": api_key, "units": "metric"}
    resp = requests.get(base, params=params, timeout=HTTP_TIMEOUT)
    resp.raise_for_status()
    data = resp.json()
    # Basic parsing with safe fallbacks
    name = data.get("name") or city
    sys = data.get("sys", {})
    country = sys.get("country")
    loc = f"{name}, {country}" if country else name
    main = data.get("main", {})
    weather_list = data.get("weather", [])
    cond = weather_list[0]["description"] if weather_list else "N/A"
    temp = main.get("temp")
    humidity = main.get("humidity")
    return {"location": loc, "temperature_c": temp, "conditions": cond, "humidity": humidity, "raw": data}


# ---------------- Mock fallback ----------------
def get_weather_mock(city: str) -> Dict[str, Any]:
    mock = {
        "Bangalore": {"location": "Bangalore, IN", "temperature_c": 28, "conditions": "partly cloudy", "humidity": 62},
        "London": {"location": "London, GB", "temperature_c": 12, "conditions": "light rain", "humidity": 85},
    }
    return mock.get(city, {"location": city, "temperature_c": 22, "conditions": "clear", "humidity": 50})
