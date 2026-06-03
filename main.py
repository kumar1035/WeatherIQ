"""
WeatherIQ — Entry Point
=======================
Run this file to launch the application:
    python main.py

Prerequisites
-------------
1. Install dependencies:
       pip install -r requirements.txt

2. Add your OpenWeatherMap API key to the .env file:
       WEATHER_API_KEY=your_actual_key_here
   Get a free key at: https://openweathermap.org/api
"""

import sys
import os

# Ensure project root is on the path when launched from any working directory
ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from gui.app import WeatherApp


def main():
    app = WeatherApp()
    app.mainloop()


if __name__ == "__main__":
    main()
