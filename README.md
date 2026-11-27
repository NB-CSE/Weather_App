# WeatherNow

A lightweight real-time weather app that uses the Open-Meteo API to display current atmospheric conditions for any city.

## Features
- Search weather by city name worldwide
- Real-time temperature with Celsius (°C) and Fahrenheit (°F) toggle
- Apparent ("feels-like") temperature, humidity, surface wind speed, and precipitation
- Weather conditions with dynamic day/night icons (Clear, Rain, Snow, Fog, Thunderstorm, etc.)
- Dynamic weather tips and advice based on current conditions
- Available in three formats:
  - **Single-page web app** (`index.html` - pure HTML/CSS/JavaScript)
  - **Streamlit web dashboard** (`app.py`)
  - **Command-line interface** (`cli.py`)
- Clean error handling for invalid cities, timeouts, and offline status

---

## Project Structure

```text
├── weather_service.py   # Core API client & data processing logic
├── app.py               # Streamlit web application
├── cli.py               # Command-line tool
├── index.html           # Standalone browser interface
├── test_weather_now.py  # Unit test suite
└── requirements.txt     # Python dependencies
```

---

## Installation & Setup

1. **Clone or download the project folder**
2. **Install requirements:**
   ```bash
   pip install -r requirements.txt
   ```

---

## How to Run

### 1. Web Page (`index.html`)
Simply double-click `index.html` or open it in your browser:
```text
C:/Users/nares/OneDrive/Desktop/Saiket System Project/index.html
```

### 2. Streamlit Dashboard
```bash
streamlit run app.py
```
Opens in your browser at `http://localhost:8501`.

### 3. Command Line (CLI)
- Interactive prompt:
  ```bash
  python cli.py
  ```
- Quick lookup:
  ```bash
  python cli.py Delhi
  python cli.py "Tokyo" -u F
  ```

---

## Running Tests

Run the test suite using Python's built-in `unittest`:
```bash
python -m unittest -v test_weather_now.py
```
Or with pytest:
```bash
pytest -v
```
