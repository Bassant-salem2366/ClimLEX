import streamlit as st

from climateguard.data import get_locations
from climateguard.risk_engine import (
    normalize_rainfall,
    normalize_water_level,
    normalize_incident,
)
from orchestrator import run_pipeline
from map_manager import create_map
from streamlit_folium import st_folium

# Page Configuration
st.set_page_config(
    page_title="Alexandria ClimateGuard",
    page_icon="🌊",
    layout="wide"
)

# Custom dashboard styling
st.markdown("""
<style>

/* Main Background */
.stApp {
    background-color: #EAF0F5;
    color: #142D42;
}

/* Main Content */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Headings */
h1, h2, h3 {
    color: #142D42 !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #102638;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF;
}

/* Buttons */
.stButton > button {
    background-color: #168C8C;
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: bold;
    padding: 0.6rem 1rem;
}

.stButton > button:hover {
    background-color: #117575;
    color: white;
    border: none;
}

/* Metrics */
[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #DCE5ED;
}

/* Dividers */
hr {
    border-color: #D3DEE8;
}

/* Metric Numbers and Labels */
[data-testid="stMetricValue"] {
    color: #102638 !important;
    font-weight: 800 !important;
}

[data-testid="stMetricLabel"] {
    color: #42566B !important;
    font-weight: 600 !important;
}

[data-testid="stMetricDelta"] {
    color: #168C8C !important;
}
</style>
""", unsafe_allow_html=True)


# ---------- HTML helpers (flat HTML: no leading spaces, no blank lines) ----------

def risk_card(label, value, color, tag="h1"):
    return (
        '<div style="background-color: white; padding: 22px; border-radius: 14px; '
        f'border-left: 6px solid {color}; box-shadow: 0 2px 8px rgba(0,0,0,0.08);">'
        f'<p style="color: #64748B; margin: 0;">{label}</p>'
        f'<{tag} style="color: {color}; margin: 8px 0;">{value}</{tag}>'
        '</div>'
    )


def recommendation_card(index, action, reason):
    return (
        '<div style="background: #FFFFFF; padding: 20px; margin-bottom: 15px; '
        'border-radius: 12px; border: 1px solid #DCE5ED; border-left: 5px solid #168C8C; '
        'box-shadow: 0 3px 10px rgba(16, 38, 56, 0.10);">'
        '<div style="color: #168C8C; font-size: 13px; font-weight: 700; margin-bottom: 8px;">'
        f'RECOMMENDATION {index}</div>'
        '<div style="color: #142D42; font-size: 18px; font-weight: 700; margin-bottom: 10px;">'
        f'📌 {action}</div>'
        '<div style="color: #42566B; font-size: 14px; line-height: 1.6;">'
        f'{reason}</div>'
        '</div>'
    )


# Dashboard Title
st.title("🌊 Alexandria ClimateGuard")
st.subheader("Climate Risk Monitoring Dashboard")

st.write(
    "Monitor environmental conditions and assess "
    "potential flood risks across Alexandria."
)

st.divider()

# Location Selection
st.sidebar.header("Environmental Inputs")

locations = get_locations()

location_names = {
    loc["name_en"]: loc for loc in locations
}

selected_location = st.sidebar.selectbox(
    "Select Location",
    list(location_names.keys())
)

# Rainfall Input
rainfall = st.sidebar.slider(
    "Rainfall (mm/hr)",
    min_value=0.0,
    max_value=50.0,
    value=10.0,
    step=0.5
)

# Water Level Input
water_level = st.sidebar.selectbox(
    "Water Accumulation Level",
    ["None", "Low", "Moderate", "High", "Severe"]
)

# Road Status Input
road_status = st.sidebar.selectbox(
    "Road Status",
    ["Open", "Partially blocked", "Blocked"]
)

# Citizen Report
citizen_report = st.sidebar.text_area(
    "Citizen Report",
    placeholder="Describe the current situation..."
)

# Normalize Inputs
rainfall_score = normalize_rainfall(rainfall)

water_score = normalize_water_level(water_level)

incident_score = normalize_incident(
    road_status,
    citizen_report
)

# Main Dashboard
st.header("Selected Location")

st.write(f"📍 {selected_location}")

st.divider()

st.header("Input Summary")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Rainfall", f"{rainfall} mm/hr")

with col2:
    st.metric("Water Level", water_level)

with col3:
    st.metric("Road Status", road_status)

st.divider()

st.header("Normalized Input Scores")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Rainfall Score", f"{rainfall_score}/100")

with col2:
    st.metric("Water Score", f"{water_score}/100")

with col3:
    st.metric("Incident Score", f"{incident_score}/100")

st.caption(
    "Input scores are normalized using the project's "
    "existing risk engine."
)

st.divider()

st.header("AI Risk Analysis")

if st.button("Analyze Risk 🌧️"):

    pipeline_input = {
        "location": selected_location,
        "rainfall": rainfall_score,
        "water_accumulation": water_score,
        "incident_severity": incident_score,
        "source": "simulated",
        "reliability": "medium",
    }

    st.session_state["analysis_result"] = run_pipeline(pipeline_input)


if "analysis_result" in st.session_state:

    result = st.session_state["analysis_result"]

    if result["status"] == "ok":

        risk = result["risk"]
        plan = result["plan"]
        comms = result["comms"]

        # Dynamic Risk Colors
        risk_colors = {
            "Low": "#16804A",
            "Medium": "#D69E00",
            "High": "#D94848",
            "Unknown": "#64748B"
        }

        risk_color = risk_colors.get(
            risk["category"],
            "#64748B"
        )

        # Risk Assessment Cards
        st.subheader("Risk Assessment")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown(
                risk_card("Risk Score", f'{risk["score"]}/100', risk_color),
                unsafe_allow_html=True
            )

        with col2:
            st.markdown(
                risk_card("Risk Category", risk["category"], risk_color),
                unsafe_allow_html=True
            )

        with col3:
            st.markdown(
                risk_card("Priority", risk["priority"], risk_color, tag="h3"),
                unsafe_allow_html=True
            )

        st.divider()

        # Agent Recommendations
        st.subheader("Agent Recommendations")

        for i, recommendation in enumerate(plan["recommendations"], 1):
            st.markdown(
                recommendation_card(
                    i,
                    recommendation["action"],
                    recommendation["reason"]
                ),
                unsafe_allow_html=True
            )

        # AI Communication Message
        st.subheader("AI Communication Message")

        st.write(comms["message"])

        st.caption(
            "AI Generated: " + str(comms["used_ai"])
        )
        
        st.divider()

        # Agent Execution Status
        st.subheader("Agent Execution Status")

        agent_names = [
            "Monitoring Agent",
            "Risk Agent",
            "Planner Agent",
            "Communication Agent"
        ]

        for agent in agent_names:
            st.success(f"✓ {agent} completed successfully")


    else:
        st.error("Pipeline failed")
        st.write(result["log"])

# ---------- Alexandria Interactive Map ----------

st.divider()
st.header("🗺️ Alexandria Interactive Map")

alexandria_map = create_map(locations)

st_folium(
    alexandria_map,
    width=None,
    height=500
)
