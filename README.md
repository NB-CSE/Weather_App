# WeatherApp

A modern, responsive real-time weather web application that fetches live atmospheric conditions worldwide using the Open-Meteo API.

---

## 📱 Live Demo (Mobile & Desktop)

👉 **Live URL:** [https://nb-cse.github.io/Weather_App/](https://nb-cse.github.io/Weather_App/)

---

## Features
- Real-time weather search for any city globally
- Mobile-first responsive UI (optimized for smartphones, tablets, and desktop)
- Temperature toggle between Celsius (°C) and Fahrenheit (°F)
- Apparent ("feels-like") temperature, humidity, wind velocity, and rainfall
- Dynamic weather conditions with day/night icons
- Weather advisories and suggestions based on current climate
- 100% serverless client-side interface (`index.html`) + Streamlit dashboard (`app.py`) + CLI tool (`cli.py`)

---

## Project Structure

```text
├── index.html           # Main web application (mobile responsive)
├── weather_service.py   # Core API client & logic
├── app.py               # Streamlit web app
├── cli.py               # Terminal CLI tool
├── test_weather_now.py  # Unit test suite
├── .nojekyll            # Ensures direct asset hosting on GitHub Pages
├── requirements.txt     # Python dependencies
└── README.md
```

---

## Local Usage

### 1. Direct Web Page
Open `index.html` in any browser or launch a local server:
```bash
python -m http.server 8000
```
Then visit `http://localhost:8000`.

### 2. Streamlit Dashboard
```bash
streamlit run app.py
```

### 3. CLI Tool
```bash
python cli.py Delhi
python cli.py "Tokyo" -u F
```

---

## Testing

Run unit tests:
```bash
python -m unittest -v test_weather_now.py
```
