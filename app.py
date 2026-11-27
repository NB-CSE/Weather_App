"""
app.py - Streamlit web app for WeatherNow
"""

import streamlit as st
from datetime import datetime
from weather_service import (
    WeatherService,
    WeatherError,
    InvalidCityError,
    CityNotFoundError,
    NetworkError,
    ServerError,
    DataFormatError,
    WeatherData
)

st.set_page_config(
    page_title="WeatherNow",
    page_icon="🌤️",
    layout="wide"
)

# Custom CSS for clean UI styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    .weather-card-day {
        background: linear-gradient(135deg, #1d4ed8 0%, #1e3a8a 100%);
        color: white;
        padding: 2rem 2.2rem;
        border-radius: 18px;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.12);
        margin-bottom: 1.5rem;
    }
    
    .weather-card-night {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
        color: white;
        padding: 2rem 2.2rem;
        border-radius: 18px;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.25);
        margin-bottom: 1.5rem;
    }

    .city-heading {
        font-size: 2.2rem;
        font-weight: 800;
        margin-bottom: 0.2rem;
    }

    .meta-text {
        font-size: 0.95rem;
        opacity: 0.85;
    }

    .temp-display {
        font-size: 4.2rem;
        font-weight: 800;
        line-height: 1;
        letter-spacing: -1px;
    }

    .condition-text {
        font-size: 1.5rem;
        font-weight: 600;
    }

    .stat-card {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 1.1rem 1.25rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
    }

    .stat-label {
        font-size: 0.8rem;
        font-weight: 700;
        text-transform: uppercase;
        color: #64748b;
        margin-bottom: 0.35rem;
    }

    .stat-val {
        font-size: 1.6rem;
        font-weight: 700;
        color: #0f172a;
    }

    .stat-desc {
        font-size: 0.8rem;
        color: #94a3b8;
        margin-top: 0.15rem;
    }

    .pill-tag {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 9999px;
        font-size: 0.85rem;
        font-weight: 600;
        background: rgba(255, 255, 255, 0.2);
    }

    .advice-bar {
        background: rgba(255, 255, 255, 0.15);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 10px;
        padding: 0.75rem 1rem;
        margin-top: 1.2rem;
        font-size: 0.95rem;
    }
</style>
""", unsafe_allow_html=True)

# State initialization
if "recent_searches" not in st.session_state:
    st.session_state.recent_searches = ["Delhi", "Mumbai", "London", "Tokyo"]

if "weather_data" not in st.session_state:
    st.session_state.weather_data = None

if "city_input_val" not in st.session_state:
    st.session_state.city_input_val = "Delhi"

if "temp_unit" not in st.session_state:
    st.session_state.temp_unit = "Celsius (°C)"

service = WeatherService()


def do_search(city_name: str):
    """Run search and save to state."""
    name = (city_name or "").strip()
    if not name:
        st.warning("Please enter a city name.")
        return

    with st.spinner("Fetching weather..."):
        try:
            data = service.get_weather(name)
            st.session_state.weather_data = data
            
            # Update history list
            if data.city in st.session_state.recent_searches:
                st.session_state.recent_searches.remove(data.city)
            st.session_state.recent_searches.insert(0, data.city)
            st.session_state.recent_searches = st.session_state.recent_searches[:6]
            
        except InvalidCityError as err:
            st.warning(f"⚠️ {err}")
        except CityNotFoundError as err:
            st.error(f"📍 {err}")
        except NetworkError as err:
            st.error(f"🌐 {err}")
        except ServerError as err:
            st.error(f"⚠️ {err}")
        except DataFormatError as err:
            st.error(f"📄 {err}")
        except Exception as err:
            st.error(f"❌ Something went wrong: {err}")


# Sidebar setup
with st.sidebar:
    st.title("🌤️ WeatherNow")
    st.caption("Simple real-time weather viewer")
    st.markdown("---")

    st.subheader("Settings")
    unit_choice = st.radio(
        "Temperature Unit",
        options=["Celsius (°C)", "Fahrenheit (°F)"],
        index=0 if st.session_state.temp_unit == "Celsius (°C)" else 1
    )
    st.session_state.temp_unit = unit_choice

    st.markdown("---")
    st.subheader("Recent Searches")
    if st.session_state.recent_searches:
        for city in st.session_state.recent_searches:
            if st.button(f"🔍 {city}", key=f"btn_{city}", use_container_width=True):
                st.session_state.city_input_val = city
                do_search(city)
                st.rerun()


# Main search area
st.title("WeatherNow")
st.markdown("Search for any city to see current atmospheric conditions.")

with st.form("search_bar_form", clear_on_submit=False):
    col1, col2 = st.columns([5, 1])
    with col1:
        user_input = st.text_input(
            "Search City",
            value=st.session_state.city_input_val,
            placeholder="Search by city (e.g. Delhi, Mumbai, London, New York...)",
            label_visibility="collapsed"
        )
    with col2:
        submitted = st.form_submit_button("Search", type="primary", use_container_width=True)

    if submitted:
        st.session_state.city_input_val = user_input
        do_search(user_input)

# Quick picks
st.markdown("**Popular:**")
quick_cols = st.columns(6)
popular = ["Delhi", "Mumbai", "Bengaluru", "London", "Tokyo", "Dubai"]
for i, p_city in enumerate(popular):
    with quick_cols[i]:
        if st.button(p_city, key=f"quick_{p_city}", use_container_width=True):
            st.session_state.city_input_val = p_city
            do_search(p_city)
            st.rerun()

# Initial load
if st.session_state.weather_data is None and user_input:
    do_search(user_input)

st.markdown("---")

# Display weather
w: WeatherData = st.session_state.weather_data

if w:
    is_f = (st.session_state.temp_unit == "Fahrenheit (°F)")
    t_val = w.temperature_fahrenheit if is_f else w.temperature
    app_val = w.apparent_temperature_fahrenheit if is_f else w.apparent_temperature
    sym = "°F" if is_f else "°C"

    card_class = "weather-card-day" if w.is_day else "weather-card-night"
    day_label = "Daytime ☀️" if w.is_day else "Nighttime 🌙"

    loc_name = w.city
    if w.region:
        loc_name += f", {w.region}"
    if w.country:
        loc_name += f", {w.country}"

    time_str = w.time.replace("T", " ") if w.time else datetime.now().strftime("%Y-%m-%d %H:%M")

    # Main Hero Box
    st.markdown(f"""
    <div class="{card_class}">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap;">
            <div>
                <div class="city-heading">{w.condition_icon} {loc_name}</div>
                <div class="meta-text">Lat {w.latitude:.2f}°, Lon {w.longitude:.2f}° &nbsp;•&nbsp; <span class="pill-tag">{day_label}</span></div>
            </div>
            <div style="text-align: right; opacity: 0.9;">
                <div style="font-size: 0.85rem;">Observed at</div>
                <div style="font-size: 1.05rem; font-weight: 600;">{time_str}</div>
            </div>
        </div>
        <div style="display: flex; align-items: baseline; gap: 1.5rem; margin-top: 1rem;">
            <div class="temp-display">{t_val:.1f}{sym}</div>
            <div class="condition-text">{w.condition_description}</div>
        </div>
        <div style="margin-top: 0.8rem; font-size: 1.05rem;">
            Feels like <strong>{app_val:.1f}{sym}</strong> &nbsp;|&nbsp; 
            Humidity <strong>{w.humidity}%</strong> &nbsp;|&nbsp; 
            Wind <strong>{w.wind_speed} {w.wind_speed_unit}</strong>
        </div>
        <div class="advice-bar">
            💡 {w.weather_advice}
        </div>
    </div>
    """, unsafe_allow_html=True)

    # 4 metrics grid
    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">Feels Like</div>
            <div class="stat-val">{app_val:.1f}{sym}</div>
            <div class="stat-desc">Apparent temperature</div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">Humidity</div>
            <div class="stat-val">{w.humidity}%</div>
            <div class="stat-desc">Relative humidity</div>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">Wind Speed</div>
            <div class="stat-val">{w.wind_speed} <span style="font-size: 0.95rem; font-weight: 500;">{w.wind_speed_unit}</span></div>
            <div class="stat-desc">Surface wind</div>
        </div>
        """, unsafe_allow_html=True)

    with c4:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">Precipitation</div>
            <div class="stat-val">{w.precipitation} <span style="font-size: 0.95rem; font-weight: 500;">{w.precipitation_unit}</span></div>
            <div class="stat-desc">Current rainfall</div>
        </div>
        """, unsafe_allow_html=True)
