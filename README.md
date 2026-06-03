# WeatherIQ 🌦️

### Intelligent Weather Forecasting Desktop Application

WeatherIQ is a modern desktop weather application built using Python and Tkinter that provides real-time weather updates, forecasts, and automatic location detection through API integration.

The application is designed with a responsive GUI, asynchronous API calls, and modular architecture to deliver a smooth user experience without UI freezing.

---

## Features

### Current Weather Information

* Real-time weather updates
* Temperature and feels-like temperature
* Humidity levels
* Wind speed
* Atmospheric pressure
* Visibility information
* Sunrise and sunset timings

### Forecasting

* Hourly weather forecast
* Multi-day weather predictions
* Dynamic weather condition updates

### User Experience

* Search weather by city name
* Automatic location detection
* Celsius / Fahrenheit conversion
* Dynamic weather icons
* Responsive GUI with non-blocking operations
* Robust error handling

---

# Tech Stack

**Language**

* Python 3.10+

**GUI**

* Tkinter

**API Integration**

* OpenWeatherMap API

**Libraries**

* requests
* python-dotenv
* Pillow
* threading

---

# Project Structure

```text
WeatherIQ/

├── main.py

├── config.py

├── .env

├── requirements.txt

│

├── gui/

│   ├── app.py

│   └── components.py

│

├── services/

│   ├── weather_service.py

│   └── location_service.py

│

├── utils/

│   └── converters.py

│

└── assets/

    └── icons/

```

---

# Installation

## Clone Repository

```bash
git clone <repository-url>

cd WeatherIQ
```

## Create Virtual Environment

```bash
python -m venv venv
```

Activate:

Windows:

```bash
venv\Scripts\activate
```

Mac/Linux:

```bash
source venv/bin/activate
```

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Environment Variables

Create a `.env` file:

```env
WEATHER_API_KEY=YOUR_API_KEY
```

Get your API key from OpenWeatherMap.

---

# Run Application

```bash
python main.py
```

---

# System Design Overview

```text
User Input / GPS

↓

GUI Layer (Tkinter)

↓

Weather Service Layer

↓

OpenWeather API

↓

JSON Parsing

↓

Display Forecast + Weather Data
```

---

# Error Handling

The application handles:

* Invalid API keys
* Invalid city names
* Network failures
* Missing input
* API response failures
* Location detection failures

---

# Future Improvements

* Weather alerts
* Air quality monitoring
* Historical weather analytics
* Offline caching
* Interactive charts
* Theme customization

---

# Key Learning Outcomes

* REST API Integration
* JSON Parsing
* Multi-threading in Python
* GUI Development with Tkinter
* Environment Variable Management
* Modular Software Architecture

---

## Author

Anuj Kumar

Built as part of Python-focused learning and internship preparation.
