"""
test_weather_now.py - Unit tests for weather service
"""

import unittest
from unittest.mock import Mock
import requests

from weather_service import (
    WeatherService,
    WeatherData,
    InvalidCityError,
    CityNotFoundError,
    NetworkError,
    ServerError,
    DataFormatError,
    get_weather_desc
)


class TestWeatherService(unittest.TestCase):
    def setUp(self):
        self.mock_session = Mock(spec=requests.Session)
        self.service = WeatherService(session=self.mock_session, timeout=5)

    def test_valid_city_returns_weather(self):
        # Mock geocoding API
        geo_resp = Mock()
        geo_resp.status_code = 200
        geo_resp.json.return_value = {
            "results": [{
                "name": "Delhi",
                "latitude": 28.65,
                "longitude": 77.23,
                "country": "India",
                "admin1": "Delhi"
            }]
        }

        # Mock forecast API
        forecast_resp = Mock()
        forecast_resp.status_code = 200
        forecast_resp.json.return_value = {
            "latitude": 28.65,
            "longitude": 77.23,
            "current_units": {
                "temperature_2m": "°C",
                "relative_humidity_2m": "%",
                "apparent_temperature": "°C",
                "wind_speed_10m": "km/h",
                "precipitation": "mm"
            },
            "current": {
                "time": "2026-11-27T12:00",
                "temperature_2m": 24.5,
                "apparent_temperature": 25.0,
                "relative_humidity_2m": 50,
                "is_day": 1,
                "precipitation": 0.0,
                "weather_code": 0,
                "wind_speed_10m": 9.5
            }
        }

        self.mock_session.get.side_effect = [geo_resp, forecast_resp]

        data = self.service.get_weather("Delhi")

        self.assertIsInstance(data, WeatherData)
        self.assertEqual(data.city, "Delhi")
        self.assertEqual(data.country, "India")
        self.assertEqual(data.temperature, 24.5)
        self.assertEqual(data.apparent_temperature, 25.0)
        self.assertEqual(data.humidity, 50)
        self.assertEqual(data.wind_speed, 9.5)
        self.assertTrue(data.is_day)
        self.assertEqual(data.weather_code, 0)
        self.assertEqual(data.condition_description, "Clear sky")
        self.assertEqual(data.condition_icon, "☀️")

    def test_city_not_found(self):
        geo_resp = Mock()
        geo_resp.status_code = 200
        geo_resp.json.return_value = {"results": []}
        self.mock_session.get.return_value = geo_resp

        with self.assertRaises(CityNotFoundError):
            self.service.get_weather("InvalidCityNameXYZ")

    def test_empty_or_whitespace_input(self):
        for bad_input in ["", "   ", " \t ", None]:
            with self.subTest(val=bad_input):
                with self.assertRaises(InvalidCityError):
                    self.service.get_weather(bad_input)

    def test_numeric_only_input(self):
        with self.assertRaises(InvalidCityError):
            self.service.get_weather("12345")

    def test_network_connection_error(self):
        self.mock_session.get.side_effect = requests.exceptions.ConnectionError("DNS failure")

        with self.assertRaises(NetworkError):
            self.service.get_weather("Paris")

    def test_network_timeout(self):
        self.mock_session.get.side_effect = requests.exceptions.Timeout("Timed out")

        with self.assertRaises(NetworkError):
            self.service.get_weather("Tokyo")

    def test_server_error_500(self):
        err_resp = Mock()
        err_resp.status_code = 500
        self.mock_session.get.return_value = err_resp

        with self.assertRaises(ServerError):
            self.service.get_weather("Berlin")

    def test_forecast_missing_current_block(self):
        geo_resp = Mock(status_code=200)
        geo_resp.json.return_value = {
            "results": [{"name": "Madrid", "latitude": 40.4, "longitude": -3.7}]
        }

        bad_forecast = Mock(status_code=200)
        bad_forecast.json.return_value = {
            "latitude": 40.4,
            "longitude": -3.7
            # 'current' key missing
        }

        self.mock_session.get.side_effect = [geo_resp, bad_forecast]

        with self.assertRaises(DataFormatError):
            self.service.get_weather("Madrid")

    def test_partial_metrics_use_defaults(self):
        geo_resp = Mock(status_code=200)
        geo_resp.json.return_value = {
            "results": [{"name": "Oslo", "latitude": 59.9, "longitude": 10.7}]
        }

        forecast_resp = Mock(status_code=200)
        forecast_resp.json.return_value = {
            "current": {
                "temperature_2m": 5.0
            }
        }

        self.mock_session.get.side_effect = [geo_resp, forecast_resp]

        weather = self.service.get_weather("Oslo")
        self.assertEqual(weather.temperature, 5.0)
        self.assertEqual(weather.apparent_temperature, 5.0)
        self.assertEqual(weather.humidity, 0)
        self.assertEqual(weather.wind_speed, 0.0)

    def test_malformed_json_response(self):
        bad_resp = Mock(status_code=200)
        bad_resp.json.side_effect = ValueError("Invalid JSON")
        self.mock_session.get.return_value = bad_resp

        with self.assertRaises(DataFormatError):
            self.service.get_weather("Sydney")

    def test_multiple_city_lookups(self):
        # First city: Tokyo
        geo1 = Mock(status_code=200)
        geo1.json.return_value = {
            "results": [{"name": "Tokyo", "latitude": 35.68, "longitude": 139.69, "country": "Japan"}]
        }
        fore1 = Mock(status_code=200)
        fore1.json.return_value = {
            "current": {
                "temperature_2m": 22.0, "apparent_temperature": 21.5,
                "relative_humidity_2m": 55, "wind_speed_10m": 8.0,
                "precipitation": 0.0, "weather_code": 0, "is_day": 1
            }
        }

        # Second city: Mumbai
        geo2 = Mock(status_code=200)
        geo2.json.return_value = {
            "results": [{"name": "Mumbai", "latitude": 19.07, "longitude": 72.87, "country": "India"}]
        }
        fore2 = Mock(status_code=200)
        fore2.json.return_value = {
            "current": {
                "temperature_2m": 31.0, "apparent_temperature": 34.5,
                "relative_humidity_2m": 72, "wind_speed_10m": 14.0,
                "precipitation": 0.0, "weather_code": 1, "is_day": 1
            }
        }

        self.mock_session.get.side_effect = [geo1, fore1, geo2, fore2]

        t_data = self.service.get_weather("Tokyo")
        m_data = self.service.get_weather("Mumbai")

        self.assertEqual(t_data.city, "Tokyo")
        self.assertEqual(t_data.temperature, 22.0)
        self.assertEqual(m_data.city, "Mumbai")
        self.assertEqual(m_data.temperature, 31.0)

    def test_fahrenheit_conversion(self):
        weather = WeatherData(
            city="Sample", country="", region="",
            latitude=0.0, longitude=0.0,
            temperature=0.0, apparent_temperature=100.0,
            humidity=50, wind_speed=10.0, weather_code=0,
            condition_description="Clear", condition_icon="☀️",
            is_day=True, precipitation=0.0
        )
        self.assertEqual(weather.temperature_fahrenheit, 32.0)
        self.assertEqual(weather.apparent_temperature_fahrenheit, 212.0)

    def test_weather_descriptions_and_icons(self):
        desc_day, icon_day = get_weather_desc(0, is_day=True)
        desc_night, icon_night = get_weather_desc(0, is_day=False)
        self.assertEqual(desc_day, "Clear sky")
        self.assertEqual(icon_day, "☀️")
        self.assertEqual(icon_night, "🌙")

        unknown_desc, unknown_icon = get_weather_desc(9999)
        self.assertEqual(unknown_desc, "Unknown")
        self.assertEqual(unknown_icon, "🌡️")

    def test_weather_advice_logic(self):
        rain = WeatherData(
            city="London", country="UK", region="", latitude=0.0, longitude=0.0,
            temperature=12.0, apparent_temperature=11.0, humidity=85, wind_speed=15.0,
            weather_code=61, condition_description="Rain", condition_icon="🌧️",
            is_day=True, precipitation=2.0
        )
        self.assertIn("umbrella", rain.weather_advice.lower())


if __name__ == "__main__":
    unittest.main()
