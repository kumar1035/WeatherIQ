"""
Unit conversion utilities for temperature, wind speed, and display formatting.
All temperature conversions assume OpenWeatherMap returns values in Kelvin.
"""


def kelvin_to_celsius(kelvin: float) -> float:
    return kelvin - 273.15


def kelvin_to_fahrenheit(kelvin: float) -> float:
    return (kelvin - 273.15) * 9 / 5 + 32


def celsius_to_fahrenheit(celsius: float) -> float:
    return celsius * 9 / 5 + 32


def fahrenheit_to_celsius(fahrenheit: float) -> float:
    return (fahrenheit - 32) * 5 / 9


def ms_to_kmh(ms: float) -> float:
    """Meters per second → kilometers per hour"""
    return ms * 3.6


def ms_to_mph(ms: float) -> float:
    """Meters per second → miles per hour"""
    return ms * 2.23694


def format_temp(kelvin: float, unit: str = "C") -> str:
    """Return a formatted temperature string with unit symbol."""
    if unit == "C":
        return f"{kelvin_to_celsius(kelvin):.1f}°C"
    return f"{kelvin_to_fahrenheit(kelvin):.1f}°F"


def format_temp_short(kelvin: float, unit: str = "C") -> str:
    """Return a shorter formatted temperature string (no decimal)."""
    if unit == "C":
        return f"{kelvin_to_celsius(kelvin):.0f}°"
    return f"{kelvin_to_fahrenheit(kelvin):.0f}°"


def format_wind(ms: float, unit: str = "C") -> str:
    """Return wind speed formatted in km/h (metric) or mph (imperial)."""
    if unit == "C":
        return f"{ms_to_kmh(ms):.1f} km/h"
    return f"{ms_to_mph(ms):.1f} mph"
