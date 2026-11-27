"""
cli.py - Command-line interface for WeatherNow
"""

import sys
import argparse
from weather_service import (
    WeatherService,
    WeatherData,
    WeatherError,
    InvalidCityError,
    CityNotFoundError,
    NetworkError,
    ServerError,
    DataFormatError,
)


def print_weather(weather: WeatherData, use_fahrenheit: bool = False):
    """Print weather report in a clean terminal card."""
    temp = weather.temperature_fahrenheit if use_fahrenheit else weather.temperature
    apparent = weather.apparent_temperature_fahrenheit if use_fahrenheit else weather.apparent_temperature
    unit = "°F" if use_fahrenheit else "°C"
    status = "Daytime ☀️" if weather.is_day else "Nighttime 🌙"

    location = weather.city
    if weather.region:
        location += f", {weather.region}"
    if weather.country:
        location += f", {weather.country}"

    time_str = weather.time.replace("T", " ") if weather.time else "Current"

    print("\n" + "=" * 50)
    print(f" {location}")
    print("=" * 50)
    print(f" Condition    : {weather.condition_icon} {weather.condition_description}")
    print(f" Temperature  : {temp:.1f} {unit} (Feels like {apparent:.1f} {unit})")
    print(f" Humidity     : {weather.humidity}%")
    print(f" Wind Speed   : {weather.wind_speed} {weather.wind_speed_unit}")
    print(f" Precipitation: {weather.precipitation} {weather.precipitation_unit}")
    print(f" Status       : {status}")
    print(f" Coordinates  : Lat {weather.latitude:.2f}°, Lon {weather.longitude:.2f}°")
    print(f" Observed at  : {time_str}")
    print(f" Tip          : {weather.weather_advice}")
    print("=" * 50 + "\n")


def fetch_weather(service: WeatherService, city: str, use_fahrenheit: bool = False):
    try:
        data = service.get_weather(city)
        print_weather(data, use_fahrenheit)
    except InvalidCityError as err:
        print(f"\n[Warning] {err}\n")
    except CityNotFoundError as err:
        print(f"\n[Not Found] {err}\n")
    except NetworkError as err:
        print(f"\n[Network Error] {err}\n")
    except ServerError as err:
        print(f"\n[Server Error] {err}\n")
    except DataFormatError as err:
        print(f"\n[Data Error] {err}\n")
    except WeatherError as err:
        print(f"\n[Error] {err}\n")
    except Exception as err:
        print(f"\n[Error] Unexpected error: {err}\n")


def interactive_loop(service: WeatherService, use_fahrenheit: bool = False):
    print("=" * 50)
    print("               WeatherNow (CLI)               ")
    print("=" * 50)
    print("Commands:")
    print("  - Enter any city name to see weather")
    print("  - Type 'unit' to toggle Celsius/Fahrenheit")
    print("  - Type 'exit' or 'q' to quit")
    print("-" * 50)

    unit_name = "Fahrenheit (°F)" if use_fahrenheit else "Celsius (°C)"
    print(f"Current unit: {unit_name}")

    while True:
        try:
            user_input = input("\nEnter city > ").strip()
            if not user_input:
                continue

            if user_input.lower() in ("q", "quit", "exit"):
                print("Bye!")
                break

            if user_input.lower() == "unit":
                use_fahrenheit = not use_fahrenheit
                unit_name = "Fahrenheit (°F)" if use_fahrenheit else "Celsius (°C)"
                print(f"Unit switched to: {unit_name}")
                continue

            fetch_weather(service, user_input, use_fahrenheit)

        except (KeyboardInterrupt, EOFError):
            print("\nBye!")
            break


def main():
    parser = argparse.ArgumentParser(description="WeatherNow CLI - Look up current weather.")
    parser.add_argument("city", nargs="?", help="City name (e.g. Delhi, London, Tokyo)")
    parser.add_argument("-u", "--unit", choices=["C", "F", "c", "f"], default="C", help="Temperature unit (C or F)")

    args = parser.parse_args()
    service = WeatherService()
    is_f = args.unit.upper() == "F"

    if args.city:
        fetch_weather(service, args.city, is_f)
    else:
        interactive_loop(service, is_f)


if __name__ == "__main__":
    main()
