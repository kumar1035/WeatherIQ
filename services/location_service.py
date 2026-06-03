"""
LocationService: detects the user's current location using IP geolocation.
No extra packages required beyond `requests`.
"""

import requests


class LocationService:
    """Fetches approximate location from public IP geolocation APIs."""

    _ENDPOINTS = [
        "http://ip-api.com/json/",
        "https://ipapi.co/json/",
    ]

    def get_current_location(self) -> dict:
        """
        Return a dict with keys: lat, lon, city, country.
        Tries multiple free IP-geolocation services in order.
        Raises ConnectionError if all attempts fail.
        """
        last_error = None

        for url in self._ENDPOINTS:
            try:
                resp = requests.get(url, timeout=6)
                resp.raise_for_status()
                data = resp.json()

                # ip-api.com format
                if data.get("status") == "success":
                    return {
                        "lat":     data["lat"],
                        "lon":     data["lon"],
                        "city":    data.get("city", "Unknown"),
                        "country": data.get("country", ""),
                    }

                # ipapi.co format
                if "latitude" in data and "longitude" in data:
                    return {
                        "lat":     data["latitude"],
                        "lon":     data["longitude"],
                        "city":    data.get("city", "Unknown"),
                        "country": data.get("country_name", ""),
                    }

            except Exception as exc:
                last_error = exc
                continue

        raise ConnectionError(
            f"Could not detect location automatically. "
            f"Last error: {last_error}"
        )
