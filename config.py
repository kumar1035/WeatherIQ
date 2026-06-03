"""
Central configuration: API settings, UI colors, and font definitions.
Loads the WEATHER_API_KEY from a .env file via python-dotenv.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ── API ──────────────────────────────────────────────────────────────────────
API_KEY: str = os.getenv("WEATHER_API_KEY", "")
BASE_URL: str = "https://api.openweathermap.org/data/2.5"
ICON_URL: str = "https://openweathermap.org/img/wn/{}@2x.png"

# ── UI Colors (dark GitHub-inspired theme) ───────────────────────────────────
COLORS = {
    "bg":             "#0d1117",
    "header":         "#010409",
    "card":           "#161b22",
    "card2":          "#1c2128",
    "border":         "#30363d",
    "text_primary":   "#e6edf3",
    "text_secondary": "#8b949e",
    "accent":         "#58a6ff",
    "accent_hover":   "#79c0ff",
    "error":          "#f85149",
    "success":        "#3fb950",
    "warning":        "#d29922",
}

# ── Fonts ─────────────────────────────────────────────────────────────────────
FONTS = {
    "title":          ("Helvetica", 20, "bold"),
    "temp":           ("Helvetica", 44, "bold"),
    "large":          ("Helvetica", 16, "bold"),
    "section_header": ("Helvetica", 13, "bold"),
    "medium":         ("Helvetica", 12),
    "medium_bold":    ("Helvetica", 12, "bold"),
    "small":          ("Helvetica", 10),
    "small_bold":     ("Helvetica", 10, "bold"),
    "tiny":           ("Helvetica", 9),
}

# ── Weather emoji fallbacks (used when icon download fails) ──────────────────
WEATHER_EMOJIS = {
    "01d": "☀",  "01n": "🌙",
    "02d": "⛅",  "02n": "🌥",
    "03d": "☁",  "03n": "☁",
    "04d": "☁",  "04n": "☁",
    "09d": "🌧",  "09n": "🌧",
    "10d": "🌦",  "10n": "🌧",
    "11d": "⛈",  "11n": "⛈",
    "13d": "❄",  "13n": "❄",
    "50d": "🌫",  "50n": "🌫",
}
