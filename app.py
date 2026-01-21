import streamlit as st
import pandas as pd
import random
import pydeck as pdk

# Initialize session state
if 'workers' not in st.session_state:
    st.session_state.workers = []

st.title("🏗️ Construction Work Helper App")

# Tabs for Labour and Service User
user_type = st.sidebar.radio("Select User Type", ["Worker (Labour)", "Service User (Contractor)"])

if user_type == "Worker (Labour)":
    st.header("🧑‍🔧 Worker Registration")

    with st.form("worker_form"):
        name = st.text_input("Name")
        age = st.number_input("Age", min_value=18, max_value=80, value=25)
        contact = st.text_input("Contact Number")
        skill = st.selectbox("Skill", ["Mason", "Painter", "Welder", "Plumber", "Electrician"])
        expected_salary = st.number_input("Expected Salary (Per Day)", min_value=100, value=500)
        location = st.text_input("Location")
        auto_loc = st.form_submit_button("📍 Auto-fill Location")

        if auto_loc:
            location = "Coimbatore"  # Simulate autofill (replace with geolocation API if needed)
            st.success("Auto-filled location: Coimbatore")

        submit = st.form_submit_button("Submit")

        if submit:
            if name and location and contact:
                lat = round(random.uniform(10.9, 11.1), 6)
                lon = round(random.uniform(76.9, 77.1), 6)
                st.session_state.workers.append({
                    "name": name,
                    "age": age,
                    "contact": contact,
                    "skill": skill,
                    "expected_salary": expected_salary,
                    "location": location,
                    "latitude": lat,
                    "longitude": lon
                })
                st.success(f"Registered {name} successfully!")
            else:
                st.error("Please fill all required fields!")

elif user_type == "Service User (Contractor)":
    st.header("🧑‍💼 Search for Workers")

    with st.form("search_form"):
        required_skill = st.selectbox("Required Skill", ["Mason", "Painter", "Welder", "Plumber", "Electrician"])
        job_lat = st.number_input("Job Latitude", value=11.0)
        job_lon = st.number_input("Job Longitude", value=77.0)
        max_distance = st.slider("Max Distance (km)", 1, 50, 10)
        submit_search = st.form_submit_button("Search Workers")

    if submit_search:
        def haversine(lat1, lon1, lat2, lon2):
            from math import radians, sin, cos, sqrt, atan2
            R = 6371  # km
            dlat = radians(lat2 - lat1)
            dlon = radians(lon2 - lon1)
            a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
            c = 2 * atan2(sqrt(a), sqrt(1 - a))
            return R * c

        matched_workers = []
        for w in st.session_state.workers:
            if w['skill'] == required_skill:
                dist = haversine(job_lat, job_lon, w['latitude'], w['longitude'])
                if dist <= max_distance:
                    w_copy = w.copy()
                    w_copy['distance_km'] = round(dist, 2)
                    matched_workers.append(w_copy)

        if matched_workers:
            df = pd.DataFrame(matched_workers)
            st.success(f"Found {len(matched_workers)} workers")
            st.dataframe(df[["name", "contact", "age", "skill", "expected_salary", "location", "distance_km"]])

            # 📍 Map
            st.subheader("📍 Worker Locations on Map")

            # Add color for skill type
            color_map = {
                "Mason": [255, 0, 0],
                "Painter": [0, 255, 0],
                "Welder": [0, 0, 255],
                "Plumber": [255, 165, 0],
                "Electrician": [128, 0, 128]
            }

            df["color"] = df["skill"].map(color_map)
            job_point = pd.DataFrame([{
                "name": "Job Location",
                "latitude": job_lat,
                "longitude": job_lon,
                "color": [0, 0, 0]
            }])

            full_map_df = pd.concat([df[["name", "latitude", "longitude", "color"]], job_point])

            st.pydeck_chart(pdk.Deck(
                map_style="mapbox://styles/mapbox/streets-v11",
                initial_view_state=pdk.ViewState(
                    latitude=job_lat,
                    longitude=job_lon,
                    zoom=11,
                    pitch=50,
                ),
                layers=[
                    pdk.Layer(
                        "ScatterplotLayer",
                        data=full_map_df,
                        get_position='[longitude, latitude]',
                        get_color='color',
                        get_radius=100,
                        pickable=True,
                        auto_highlight=True,
                    ),
                ],
                tooltip={"text": "{name}"}
            ))
        else:
            st.warning("No workers found within specified distance.")
            
