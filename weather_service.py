"""
weather_service.py - Weather data fetcher using Open-Meteo API
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any, Tuple
import requests


class WeatherError(Exception):
    """Base error for weather service."""
    pass


class InvalidCityError(WeatherError):
    """Raised when the city name input is invalid or empty."""
    pass


class CityNotFoundError(WeatherError):
    """Raised when the city cannot be found."""
    pass


class NetworkError(WeatherError):
    """Raised when there's an issue connecting to the API."""
    pass


class ServerError(WeatherError):
    """Raised when the weather API server returns 5xx."""
    pass


class DataFormatError(WeatherError):
    """Raised when the API returns unexpected or corrupted data."""
    pass


# Mapping for WMO weather codes (Open-Meteo standard)
WEATHER_CODES: Dict[int, Dict[str, str]] = {
    0: {"desc": "Clear sky", "day": "☀️", "night": "🌙"},
    1: {"desc": "Mainly clear", "day": "🌤️", "night": "🌤️"},
    2: {"desc": "Partly cloudy", "day": "⛅", "night": "☁️"},
    3: {"desc": "Overcast", "day": "☁️", "night": "☁️"},
    45: {"desc": "Foggy", "day": "🌫️", "night": "🌫️"},
    48: {"desc": "Icy fog", "day": "🌫️", "night": "🌫️"},
    51: {"desc": "Light drizzle", "day": "🌦️", "night": "🌧️"},
    53: {"desc": "Drizzle", "day": "🌦️", "night": "🌧️"},
    55: {"desc": "Heavy drizzle", "day": "🌧️", "night": "🌧️"},
    56: {"desc": "Freezing drizzle", "day": "🌧️❄️", "night": "🌧️❄️"},
    57: {"desc": "Dense freezing drizzle", "day": "🌧️❄️", "night": "🌧️❄️"},
    61: {"desc": "Slight rain", "day": "🌦️", "night": "🌧️"},
    63: {"desc": "Moderate rain", "day": "🌧️", "night": "🌧️"},
    65: {"desc": "Heavy rain", "day": "🌧️", "night": "🌧️"},
    66: {"desc": "Freezing rain", "day": "🌧️🧊", "night": "🌧️🧊"},
    67: {"desc": "Heavy freezing rain", "day": "🌧️🧊", "night": "🌧️🧊"},
    71: {"desc": "Light snow", "day": "🌨️", "night": "🌨️"},
    73: {"desc": "Moderate snow", "day": "🌨️", "night": "🌨️"},
    75: {"desc": "Heavy snow", "day": "❄️", "night": "❄️"},
    77: {"desc": "Snow grains", "day": "🌨️", "night": "🌨️"},
    80: {"desc": "Rain showers", "day": "🌦️", "night": "🌧️"},
    81: {"desc": "Heavy rain showers", "day": "🌧️", "night": "🌧️"},
    82: {"desc": "Violent rain showers", "day": "⛈️", "night": "⛈️"},
    85: {"desc": "Snow showers", "day": "🌨️", "night": "🌨️"},
    86: {"desc": "Heavy snow showers", "day": "❄️", "night": "❄️"},
    95: {"desc": "Thunderstorm", "day": "⛈️", "night": "⛈️"},
    96: {"desc": "Thunderstorm with hail", "day": "⛈️", "night": "⛈️"},
    99: {"desc": "Severe thunderstorm", "day": "⛈️", "night": "⛈️"},
}


def get_weather_desc(code: int, is_day: bool = True) -> Tuple[str, str]:
    """Helper to get description and emoji for a weather code."""
    data = WEATHER_CODES.get(code)
    if data:
        icon = data["day"] if is_day else data["night"]
        return data["desc"], icon
    return "Unknown", "🌡️"


@dataclass
class WeatherData:
    city: str
    country: str
    region: str
    latitude: float
    longitude: float
    temperature: float
    apparent_temperature: float
    humidity: int
    wind_speed: float
    weather_code: int
    condition_description: str
    condition_icon: str
    is_day: bool
    precipitation: float
    time: str = ""
    temperature_unit: str = "°C"
    apparent_temperature_unit: str = "°C"
    humidity_unit: str = "%"
    wind_speed_unit: str = "km/h"
    precipitation_unit: str = "mm"

    @property
    def temperature_fahrenheit(self) -> float:
        return round((self.temperature * 9 / 5) + 32, 1)

    @property
    def apparent_temperature_fahrenheit(self) -> float:
        return round((self.apparent_temperature * 9 / 5) + 32, 1)

    @property
    def weather_advice(self) -> str:
        if self.weather_code in (95, 96, 99):
            return "Thunderstorm warning - better to stay indoors."
        elif self.weather_code in (71, 73, 75, 77, 85, 86):
            return "Snow expected. Stay warm and watch the roads."
        elif self.weather_code in (61, 63, 65, 80, 81, 82) or self.precipitation > 0.5:
            return "It's raining outside. Carry an umbrella."
        elif self.weather_code in (51, 53, 55, 56, 57):
            return "Light drizzle outside. A light jacket will help."
        elif self.weather_code in (45, 48):
            return "Low visibility due to fog. Drive safe."
        elif self.weather_code == 0:
            return "Clear skies today! Great weather to step out."
        elif self.weather_code in (1, 2):
            return "Nice and pleasant weather outside."
        elif self.weather_code == 3:
            return "Cloudy day. Cool and breezy."
        return "Check forecast updates if you're traveling."


# Backwards compatibility aliases so any existing imports don't break
WeatherAppError = WeatherError
InvalidInputError = InvalidCityError
APIServerError = ServerError
DataParsingError = DataFormatError
interpret_weather_code = get_weather_desc


class WeatherService:
    def __init__(self, session: Optional[requests.Session] = None, timeout: int = 10):
        self.session = session or requests.Session()
        self.timeout = timeout
        self.geo_url = "https://geocoding-api.open-meteo.com/v1/search"
        self.forecast_url = "https://api.open-meteo.com/v1/forecast"

    def clean_city_input(self, city: Optional[str]) -> str:
        """Sanitize and validate city name."""
        if not city or not city.strip():
            raise InvalidCityError("Please enter a valid city name.")
        
        name = city.strip()
        if len(name) < 2:
            raise InvalidCityError("City name is too short (min 2 characters).")
        if len(name) > 100:
            raise InvalidCityError("City name is too long.")
        if name.isdigit():
            raise InvalidCityError("City name cannot consist solely of numbers.")
            
        return name

    # Alias for compatibility with previous naming
    validate_city_name = clean_city_input

    def get_coordinates(self, city: str) -> Dict[str, Any]:
        """Look up coordinates for a city name."""
        cleaned = self.clean_city_input(city)
        params = {
            "name": cleaned,
            "count": 1,
            "language": "en",
            "format": "json"
        }

        try:
            res = self.session.get(self.geo_url, params=params, timeout=self.timeout)
        except requests.exceptions.Timeout as err:
            raise NetworkError("Request timed out. Please check your connection.") from err
        except requests.exceptions.ConnectionError as err:
            raise NetworkError("Unable to connect. Please check your internet connection.") from err
        except requests.exceptions.RequestException as err:
            raise WeatherError(f"Network error: {err}") from err

        if res.status_code >= 500:
            raise ServerError(f"Weather service is temporarily unavailable (status {res.status_code}).")
        if res.status_code != 200:
            raise WeatherError(f"Failed to fetch coordinates (status {res.status_code}).")

        try:
            payload = res.json()
        except ValueError as err:
            raise DataFormatError("Could not parse response from geocoding API.") from err

        if not isinstance(payload, dict):
            raise DataFormatError("Invalid geocoding response format.")

        results = payload.get("results")
        if not results or not isinstance(results, list):
            raise CityNotFoundError(f"City '{cleaned}' not found. Please check spelling.")

        first = results[0]
        if not isinstance(first, dict) or "latitude" not in first or "longitude" not in first:
            raise DataFormatError("Coordinates missing in API response.")

        return {
            "name": first.get("name", cleaned),
            "latitude": float(first["latitude"]),
            "longitude": float(first["longitude"]),
            "country": first.get("country", ""),
            "region": first.get("admin1", "")
        }

    def get_weather_by_coordinates(self, lat: float, lon: float, location_info: Optional[Dict[str, Any]] = None) -> WeatherData:
        """Fetch current weather metrics for given coordinates."""
        params = {
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,is_day,precipitation,weather_code,wind_speed_10m",
            "timezone": "auto"
        }

        try:
            res = self.session.get(self.forecast_url, params=params, timeout=self.timeout)
        except requests.exceptions.Timeout as err:
            raise NetworkError("Request timed out while fetching weather.") from err
        except requests.exceptions.ConnectionError as err:
            raise NetworkError("Unable to connect to weather forecast service.") from err
        except requests.exceptions.RequestException as err:
            raise WeatherError(f"Forecast network error: {err}") from err

        if res.status_code >= 500:
            raise ServerError(f"Forecast service error (status {res.status_code}).")
        if res.status_code != 200:
            raise WeatherError(f"Forecast API returned status {res.status_code}.")

        try:
            payload = res.json()
        except ValueError as err:
            raise DataFormatError("Failed to decode forecast response.") from err

        if not isinstance(payload, dict):
            raise DataFormatError("Invalid response from forecast API.")

        curr = payload.get("current")
        if not curr or not isinstance(curr, dict):
            raise DataFormatError("Current weather data is missing in response.")

        units = payload.get("current_units")
        if not isinstance(units, dict):
            units = {}

        # Safely extract metrics with fallbacks
        try:
            temp = float(curr.get("temperature_2m", 0.0))
            apparent = float(curr.get("apparent_temperature", temp))
            humidity = int(curr.get("relative_humidity_2m", 0))
            wind = float(curr.get("wind_speed_10m", 0.0))
            code = int(curr.get("weather_code", 0))
            is_day = bool(curr.get("is_day", 1))
            precip = float(curr.get("precipitation", 0.0))
            time_str = str(curr.get("time", ""))
        except (ValueError, TypeError) as err:
            raise DataFormatError(f"Error reading weather metrics: {err}") from err

        desc, icon = get_weather_desc(code, is_day=is_day)
        
        info = location_info if isinstance(location_info, dict) else {}
        city_name = info.get("name", "Unknown")
        country = info.get("country", "")
        region = info.get("region", "")

        return WeatherData(
            city=city_name,
            country=country,
            region=region,
            latitude=lat,
            longitude=lon,
            temperature=temp,
            apparent_temperature=apparent,
            humidity=humidity,
            wind_speed=wind,
            weather_code=code,
            condition_description=desc,
            condition_icon=icon,
            is_day=is_day,
            precipitation=precip,
            time=time_str,
            temperature_unit=units.get("temperature_2m", "°C"),
            apparent_temperature_unit=units.get("apparent_temperature", "°C"),
            humidity_unit=units.get("relative_humidity_2m", "%"),
            wind_speed_unit=units.get("wind_speed_10m", "km/h"),
            precipitation_unit=units.get("precipitation", "mm")
        )

    def get_weather(self, city: str) -> WeatherData:
        """Complete helper to fetch weather by city name."""
        coords = self.get_coordinates(city)
        return self.get_weather_by_coordinates(
            lat=coords["latitude"],
            lon=coords["longitude"],
            location_info=coords
        )
