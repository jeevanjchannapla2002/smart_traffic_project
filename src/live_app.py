import streamlit as st
import joblib
import pandas as pd
import numpy as np
import time
from datetime import datetime
import folium
from streamlit_folium import st_folium
import sqlite3
from geopy.geocoders import Nominatim

# =======================
# DATABASE SETUP
# =======================
def init_db():
    conn = sqlite3.connect("traffic.db")
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS violations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        time TEXT,
        lat REAL,
        lon REAL,
        heading REAL,
        road REAL,
        angle_diff REAL
    )
    """)
    conn.commit()
    conn.close()

def insert_violation(data):
    conn = sqlite3.connect("traffic.db")
    c = conn.cursor()
    c.execute("""
    INSERT INTO violations (time, lat, lon, heading, road, angle_diff)
    VALUES (?, ?, ?, ?, ?, ?)
    """, data)
    conn.commit()
    conn.close()

init_db()

# =======================
# LOAD MODEL + REAL ACCURACY
# =======================
model = joblib.load("model.pkl")

# 🔥 FIXED ACCURACY LOADING
trained_accuracy = 0
try:
    with open("model_metrics.txt", "r") as f:
        content = f.read().strip()
        if "Accuracy:" in content:
            trained_accuracy = float(content.split(":")[1]) * 100
except:
    trained_accuracy = 0

# =======================
# LOCATION SUPPORT (GLOBAL)
# =======================
@st.cache_data
def get_coordinates(place):
    geolocator = Nominatim(user_agent="traffic_app")
    loc = geolocator.geocode(place)
    if loc:
        return loc.latitude, loc.longitude
    return 12.9716, 77.5946

# =======================
# UI DESIGN
# =======================
st.set_page_config(page_title="Smart Traffic AI", layout="wide")

st.image("https://cdn-icons-png.flaticon.com/512/1995/1995470.png", width=80)

st.title("🚦 AI Traffic Intelligence System")
st.markdown("### Real-Time Monitoring • Machine Learning • Smart City")

st.markdown("""
<style>
.metric-card {
    background-color: #1f2937;
    padding: 15px;
    border-radius: 10px;
    color: white;
    text-align: center;
}
</style>
""", unsafe_allow_html=True)

# =======================
# LOCATION INPUT
# =======================
location = st.text_input("🌍 Enter City", "Bangalore")
BASE_LAT, BASE_LON = get_coordinates(location)

# =======================
# SETTINGS
# =======================
num_vehicles = st.slider("Number of Vehicles", 1, 200, 50)

# =======================
# SESSION STATE
# =======================
if "history" not in st.session_state:
    st.session_state.history = []

if "vehicles" not in st.session_state or len(st.session_state.vehicles) != num_vehicles:
    st.session_state.vehicles = []
    for _ in range(num_vehicles):
        st.session_state.vehicles.append({
            "lat": BASE_LAT + np.random.uniform(-0.02, 0.02),
            "lon": BASE_LON + np.random.uniform(-0.02, 0.02),
            "heading": np.random.randint(0, 360)
        })

# =======================
# SIMULATION
# =======================
results = []
m = folium.Map(location=[BASE_LAT, BASE_LON], zoom_start=13)

violations_count = 0

for v in st.session_state.vehicles:

    v["lat"] += np.random.uniform(-0.0007, 0.0007)
    v["lon"] += np.random.uniform(-0.0007, 0.0007)

    if np.random.rand() > 0.5:
        road = (v["heading"] + 180) % 360
    else:
        road = (v["heading"] + np.random.randint(-20, 20)) % 360

    diff = abs(v["heading"] - road)
    diff = min(diff, 360 - diff)

    pred = model.predict([[v["heading"], road, diff]])[0]

    if pred:
        violations_count += 1

        insert_violation((
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            v["lat"],
            v["lon"],
            v["heading"],
            road,
            diff
        ))

    color = "red" if pred else "green"

    folium.CircleMarker(
        location=[v["lat"], v["lon"]],
        radius=5,
        color=color,
        fill=True,
        fill_color=color
    ).add_to(m)

    results.append({
        "Time": datetime.now().strftime("%H:%M:%S"),
        "Heading": v["heading"],
        "Road": road,
        "Angle Diff": round(diff, 2),
        "Violation": pred
    })

df = pd.DataFrame(results)

# =======================
# HISTORY
# =======================
st.session_state.history.append({
    "time": datetime.now(),
    "violations": violations_count,
    "total": num_vehicles
})

history_df = pd.DataFrame(st.session_state.history)

# =======================
# MAP
# =======================
st.subheader("🗺️ Live Traffic Map")
st_folium(m, width=1000, height=500)

# =======================
# METRICS (FINAL FIX)
# =======================
col1, col2, col3 = st.columns(3)

col1.markdown(f"<div class='metric-card'>🚗 Vehicles<br><h2>{num_vehicles}</h2></div>", unsafe_allow_html=True)
col2.markdown(f"<div class='metric-card'>🚨 Violations<br><h2>{violations_count}</h2></div>", unsafe_allow_html=True)
col3.markdown(f"<div class='metric-card'>🎯 Model Accuracy<br><h2>{trained_accuracy:.2f}%</h2></div>", unsafe_allow_html=True)

# =======================
# GRAPHS
# =======================
st.subheader("📈 Analytics")

if len(history_df) > 1:
    colA, colB = st.columns(2)

    with colA:
        st.line_chart(history_df.set_index("time")["violations"])

    with colB:
        st.area_chart(history_df.set_index("time")["total"])

# =======================
# TABLE
# =======================
st.subheader("📊 Live Monitoring Table")
df["Violation"] = df["Violation"].apply(lambda x: "🚨 YES" if x else "✅ NO")
st.dataframe(df, use_container_width=True)

# =======================
# DATABASE VIEW
# =======================
st.subheader("📁 Stored Violations")

conn = sqlite3.connect("traffic.db")
df_db = pd.read_sql("SELECT * FROM violations ORDER BY id DESC LIMIT 50", conn)
conn.close()

st.dataframe(df_db, use_container_width=True)

# =======================
# AUTO REFRESH
# =======================
time.sleep(1)
st.rerun()