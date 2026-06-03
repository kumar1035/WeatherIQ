"""
WeatherService: wraps the OpenWeatherMap API.
Provides current weather, 5-day/3-hour forecast, and icon downloads.
All responses are parsed into clean dicts ready for the UI.
"""

import io
import threading
from datetime import datetime

import requests

import config
from utils.converters import (
    format_temp,
    format_temp_short,
    format_wind,
)


class WeatherService:
    """Handles all communication with the OpenWeatherMap REST API."""

    def __init__(self):
        self._icon_cache: dict = {}          # icon_code → PIL ImageTk.PhotoImage
        self._icon_lock = threading.Lock()

    # ── Public fetch methods ──────────────────────────────────────────────────

    def get_current_weather(
        self,
        city: str | None = None,
        lat: float | None = None,
        lon: float | None = None,
    ) -> dict:
        """Fetch raw current weather JSON from OpenWeatherMap."""
        self._require_api_key()
        params = {"appid": config.API_KEY}

        if city:
            params["q"] = city
        elif lat is not None and lon is not None:
            params["lat"] = lat
            params["lon"] = lon
        else:
            raise ValueError("Provide either a city name or lat/lon coordinates.")

        resp = requests.get(f"{config.BASE_URL}/weather", params=params, timeout=10)
        self._check_response(resp, city)
        return resp.json()

    def get_forecast(
        self,
        city: str | None = None,
        lat: float | None = None,
        lon: float | None = None,
    ) -> dict:
        """Fetch 5-day / 3-hour forecast JSON from OpenWeatherMap."""
        self._require_api_key()
        params = {"appid": config.API_KEY, "cnt": 40}

        if city:
            params["q"] = city
        elif lat is not None and lon is not None:
            params["lat"] = lat
            params["lon"] = lon
        else:
            raise ValueError("Provide either a city name or lat/lon coordinates.")

        resp = requests.get(f"{config.BASE_URL}/forecast", params=params, timeout=10)
        self._check_response(resp, city)
        return resp.json()

    # ── Parsing helpers ───────────────────────────────────────────────────────

    def parse_current_weather(self, data: dict, unit: str = "C") -> dict:
        """Convert raw API response into a flat display dict."""
        return {
            "city":        data["name"],
            "country":     data["sys"]["country"],
            "temp":        format_temp(data["main"]["temp"], unit),
            "feels_like":  format_temp(data["main"]["feels_like"], unit),
            "humidity":    f"{data['main']['humidity']}%",
            "wind_speed":  format_wind(data["wind"]["speed"], unit),
            "pressure":    f"{data['main']['pressure']} hPa",
            "condition":   data["weather"][0]["description"].title(),
            "icon":        data["weather"][0]["icon"],
            "visibility":  f"{data.get('visibility', 0) / 1000:.1f} km",
            "sunrise":     datetime.fromtimestamp(data["sys"]["sunrise"]).strftime("%H:%M"),
            "sunset":      datetime.fromtimestamp(data["sys"]["sunset"]).strftime("%H:%M"),
        }

    def parse_forecast(self, data: dict, unit: str = "C") -> tuple[list, list]:
        """
        Split 5-day/3-hour forecast into:
          - hourly: list of next 8 slots (24 h)
          - daily:  list of up to 6 day summaries
        """
        hourly = []
        daily_map: dict = {}

        for item in data["list"]:
            dt = datetime.fromtimestamp(item["dt"])
            temp_k = item["main"]["temp"]
            icon   = item["weather"][0]["icon"]
            cond   = item["weather"][0]["description"].title()

            # Hourly slots (first 8 = next 24 h)
            if len(hourly) < 8:
                # strftime("%I") gives zero-padded hour; strip leading zero cross-platform
                hour_str = dt.strftime("%I %p").lstrip("0") or "12 AM"
                hourly.append({
                    "time":      hour_str,
                    "temp":      format_temp_short(temp_k, unit),
                    "icon":      icon,
                    "condition": cond,
                })

            # Aggregate into daily buckets
            day_key = dt.strftime("%Y-%m-%d")
            if day_key not in daily_map:
                daily_map[day_key] = {
                    "day":    dt.strftime("%A"),
                    "date":   dt.strftime("%b %d"),
                    "temps":  [],
                    "icons":  [],
                    "conds":  [],
                }
            daily_map[day_key]["temps"].append(temp_k)
            daily_map[day_key]["icons"].append(icon)
            daily_map[day_key]["conds"].append(cond)

        daily = []
        unit_sym = "°C" if unit == "C" else "°F"
        from utils.converters import kelvin_to_celsius, kelvin_to_fahrenheit
        convert = kelvin_to_celsius if unit == "C" else kelvin_to_fahrenheit

        for day_data in list(daily_map.values())[:6]:
            temps   = day_data["temps"]
            hi      = convert(max(temps))
            lo      = convert(min(temps))
            mid_idx = len(day_data["icons"]) // 2
            daily.append({
                "day":       day_data["day"],
                "date":      day_data["date"],
                "high":      f"{hi:.0f}{unit_sym}",
                "low":       f"{lo:.0f}{unit_sym}",
                "icon":      day_data["icons"][mid_idx],
                "condition": max(set(day_data["conds"]), key=day_data["conds"].count),
            })

        return hourly, daily

    # ── Icon loader (cached, PIL-optional) ────────────────────────────────────

    def fetch_icon_image(self, icon_code: str, size: tuple = (50, 50)):
        """
        Download icon from OpenWeatherMap CDN and return a PIL ImageTk.PhotoImage.
        Returns None if PIL is unavailable or the download fails.
        Result is cached by (icon_code, size).
        """
        cache_key = (icon_code, size)
        with self._icon_lock:
            if cache_key in self._icon_cache:
                return self._icon_cache[cache_key]

        try:
            from PIL import Image, ImageTk
            url  = config.ICON_URL.format(icon_code)
            resp = requests.get(url, timeout=5)
            resp.raise_for_status()
            img   = Image.open(io.BytesIO(resp.content)).resize(size, Image.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            with self._icon_lock:
                self._icon_cache[cache_key] = photo
            return photo
        except Exception:
            return None

    # ── Internal helpers ──────────────────────────────────────────────────────

    def _require_api_key(self):
        if not config.API_KEY or config.API_KEY == "your_openweathermap_api_key_here":
            raise ValueError(
                "No API key found. Add WEATHER_API_KEY=<your_key> to the .env file."
            )

    @staticmethod
    def _check_response(resp: requests.Response, city: str | None):
        if resp.status_code == 200:
            return
        if resp.status_code == 401:
            raise ValueError("Invalid API key. Check your WEATHER_API_KEY in .env.")
        if resp.status_code == 404:
            label = f"'{city}'" if city else "the given coordinates"
            raise ValueError(f"City {label} not found. Try a different spelling.")
        if resp.status_code == 429:
            raise ConnectionError("API rate limit reached. Please wait a moment.")
        raise ConnectionError(f"API error {resp.status_code}: {resp.text[:120]}")
