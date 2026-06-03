# WeatherIQ — Advanced Weather Application

A polished desktop weather app built with Python + Tkinter, powered by the
OpenWeatherMap API.

---

## Features

| Feature | Details |
|---|---|
| City search | Type any city name and press Enter or click Search |
| GPS / auto-location | One click detects your location via IP geolocation |
| Current weather | Temperature, Feels Like, Humidity, Wind, Pressure, Visibility, Sunrise/Sunset |
| Hourly forecast | Next 8 time slots (≈ 24 h) with icons and temperatures |
| 5-day forecast | Daily high / low + dominant condition per day |
| Unit switching | Toggle °C ↔ °F on the fly — data refreshes instantly |
| Weather icons | Downloaded from OpenWeatherMap CDN and cached in memory |
| Emoji fallback | If Pillow or network is unavailable, uses Unicode weather symbols |
| Non-blocking UI | All API calls run in background threads — the window never freezes |
| Error handling | Invalid key, city not found, no internet, empty input — all handled gracefully |

---

## Project Structure

```
WeatherIQ/
├── main.py                  # Entry point
├── config.py                # API settings, theme colors, fonts
├── .env                     # Your API key (never commit this)
├── requirements.txt
│
├── gui/
│   ├── app.py               # Main Tkinter window & controller
│   └── components.py        # Reusable widgets (cards, rows, spinner…)
│
├── services/
│   ├── weather_service.py   # OpenWeatherMap API calls + parsing
│   └── location_service.py  # IP-based auto location detection
│
├── utils/
│   └── converters.py        # Temperature & wind unit conversions
│
└── assets/
    └── icons/               # (reserved for offline icon cache)
```

---

## Quick Start

### 1. Get a free API key

Sign up at <https://openweathermap.org/api> → choose the **Free** plan →
copy your key from the dashboard.

### 2. Set your API key

Open `.env` (already present in the project folder) and replace the
placeholder:

```
WEATHER_API_KEY=paste_your_key_here
```

> Note: new keys take ~10 minutes to activate after registration.

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

All dependencies:

| Package | Purpose |
|---|---|
| `requests` | HTTP calls to the weather and location APIs |
| `Pillow` | Download and display weather icon images |
| `python-dotenv` | Load the API key from `.env` |
| `geopy` | Optional — reserved for future geocoding features |

### 4. Run the app

```bash
python main.py
```

---

## Usage

* **Search**: Type a city name in the search box and press **Enter** or click **Search**.
* **Auto location**: Click **📍 My Location** to detect your city automatically.
* **Switch units**: Click **°C** or **°F** in the top-right corner. The app
  re-fetches data immediately in the new unit.
* **Scroll**: Use your mouse wheel or the scrollbar to see the full forecast.

---

## Troubleshooting

| Error | Fix |
|---|---|
| `No API key found` | Edit `.env` and set `WEATHER_API_KEY=<your_key>` |
| `Invalid API key` | Check for typos; new keys take ~10 min to activate |
| `City not found` | Try a different spelling or include the country code (e.g. `Paris,FR`) |
| `Could not detect location` | Your network may block IP geolocation; use the search box instead |
| Icons not showing | Ensure Pillow is installed: `pip install Pillow` |

---

## Tech Stack

- **Python 3.10+**
- **Tkinter** (bundled with Python — no extra install needed)
- **OpenWeatherMap API** (free tier)
- **python-dotenv** · **requests** · **Pillow**
