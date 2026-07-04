# ☁️ WeatherIQ

A polished, real-time weather desktop app built with **Python + Tkinter**, powered by the **OpenWeatherMap API**. Search any city, or auto-detect your location by IP, and get current conditions plus hourly and 5-day forecasts — all in a smooth, dark-themed GUI.

---

## ✨ Features

**Current Conditions**
- Real-time temperature (with °C / °F toggle) and "feels like" temperature
- Weather condition description (e.g. "Light Rain") with matching icon
- Humidity, wind speed, pressure, visibility, sunrise & sunset times

**Forecasts**
- Hourly forecast strip — next 24 hours in 3-hour steps, horizontally scrollable
- 5-day forecast list with daily high/low and condition icons

**User Experience**
- Search by city name, or click **📍 My Location** for automatic IP-based geolocation
- One-click Celsius / Fahrenheit unit switch that re-fetches and reformats all data
- Weather icons loaded from the OpenWeatherMap CDN, with emoji fallback if the icon can't be downloaded
- Non-blocking UI — all network calls run on background threads with a loading spinner
- Friendly in-app error messages for invalid input, city-not-found, bad API key, rate limits, and network failures (no terminal prints)
- Input validation rejects empty or too-short city names before any request is made

---

## 🛠 Tech Stack

| Layer            | Choice                                   |
|------------------|-------------------------------------------|
| Language         | Python 3.10+                              |
| GUI              | Tkinter (bundled with Python)              |
| Weather data     | OpenWeatherMap API (Current + 5-day/3-hour forecast) |
| Geolocation      | IP-based lookup via ip-api.com / ipapi.co  |
| Images           | Pillow (icon download + resize)            |
| Config           | python-dotenv                              |
| HTTP             | requests                                   |

---

## 📁 Project Structure

```
WeatherIQ/
├── main.py                     # Entry point — launches the Tkinter app
├── config.py                   # API keys, colors, fonts, emoji fallbacks (loads .env)
├── requirements.txt
├── .env                         # WEATHER_API_KEY (not committed)
│
├── gui/
│   ├── app.py                   # Main window: layout, search, state, rendering
│   └── components.py            # Reusable widgets (cards, rows, spinner, etc.)
│
├── services/
│   ├── weather_service.py       # OpenWeatherMap API calls + response parsing
│   └── location_service.py      # IP-based geolocation lookup
│
├── utils/
│   └── converters.py            # Kelvin ↔ Celsius/Fahrenheit, m/s ↔ km/h/mph
│
└── assets/
    └── icons/                   # Local icon assets
```

---

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone <repository-url>
cd WeatherIQ
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

```bash
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure your API key

Get a free API key from [openweathermap.org](https://openweathermap.org/api) (free tier: 60 calls/minute), then create a `.env` file in the project root:

```env
WEATHER_API_KEY=your_actual_key_here
```

### 5. Run the app

```bash
python main.py
```

---

## 🧭 How It Works

```
City name / "My Location" click
        │
        ▼
GUI Layer (Tkinter)  ──background thread──▶  Services Layer
        │                                        │
        │                              WeatherService ──▶ OpenWeatherMap API
        │                              LocationService ──▶ IP Geolocation API
        │                                        │
        ▼                                        ▼
Render current + hourly + daily  ◀──  Parsed JSON (units applied)
```

- All API calls happen on a background `threading.Thread`, with results marshaled back to the UI via `after(0, ...)` — the window never freezes during a fetch.
- Switching units re-fetches and reformats using the last search (city or coordinates) instead of just relabeling stale numbers.

---

## ⚠️ Error Handling

Handled gracefully, in the GUI status bar (never as terminal output):

- Empty or too-short city input
- City not found (`404`)
- Invalid or missing API key (`401`)
- API rate limit exceeded (`429`)
- Network timeouts / connection failures
- IP-geolocation failures (falls back across two providers before failing)

---

## 🔮 Future Improvements

- Weather alerts & air quality index
- Historical weather trends and charts
- Offline caching of last-known results
- Theme customization (light mode)

---

## 📚 Key Learning Outcomes

- Consuming and parsing REST/JSON APIs
- Multi-threaded GUI programming (keeping Tkinter responsive during I/O)
- Building modular, service-oriented Python architecture
- Environment-based secrets management with `python-dotenv`
- Unit conversion and data formatting for user-facing display
