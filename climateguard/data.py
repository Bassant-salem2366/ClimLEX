import pandas as pd
ALEXANDRIA_LOCATIONS = [
    {
        "id": "sidi_gaber",
        "name_en": "Sidi Gaber",
        "name_ar": "سيدي جابر",
        "lat": 31.2196,
        "lon": 29.9417,
        "primary_road": "Port Said Street / Sidi Gaber Station Axis",
        "alternative_routes": [
            "El-Horreya Road (Abu Qir)",
            "Mahmoudiya Axis",
        ],
    },
    {
        "id":"raml_station",
        "name_en":"Raml Station",
        "name_ar":"محطة الرمل",
        "lat":31.2001,
        "lon":29.9001,
        "primary_road":"Saad Zaghloul Square & Corniche Downtown",
        "alternative_routes": [
                    
                        "Sultan Hussein Street",
                        "El-Horreya Road via Nabi Daniel",
                    
                ],
    },
    {
        "id":"miami",
                "name_en":"Miami",
                "name_ar":"ميامي",
                "lat":31.2665,
                "lon":30.0056,
                "primary_road":"Gamal Abdel Nasser Street & Miami Corniche",
                "alternative_routes": [
                            
                                "Mostafa Kamel Street",
                                "International Coastal Road connector",
                            
                        ],
    },
    {
        "id":"el-montaza",
        "name_en":"El-Montaza",
        "name_ar":"المنتزة",
        "lat":31.2886,
        "lon":30.0167,
        "primary_road":"El-Geish Road (Montaza Coast)",
        "alternative_routes": [
                    
                        "El-Maamoura  Abu Qir Road",
                        "Gamal Abdel Nasser Extension",
                    
                ],
    },
    {
        "id":"el-mansheya",
        "name_en":"El-Mansheya",
        "name_ar":"المنشية",
        "lat":31.1992,
        "lon":29.8925,
        "primary_road":"Ahmed Orabi Square & El-Nasr Street",
        "alternative_routes": [
                    
                        "Salah Salem Street",
                        "El-Saba Banat  El-Horreya connector",
                    
                ],
    }
]
# SAMPLE_SCENARIOS
SAMPLE_SCENARIOS = {
    "low_light_rain": {
        "scenario_name": "Low Risk – Light Rain & Clear Roads",
        "location_id": "el-montaza",
        "rainfall_mm_hr": 6.0,
        "water_level_label": "Low",
        "road_status": "Open",
        "citizen_report": "",
    },
    "medium_moderate_rain": {
        "scenario_name": "Medium Risk – Moderate Rain & Ponding",
        "location_id": "miami",
        "rainfall_mm_hr": 22.0,
        "water_level_label": "Moderate",
        "road_status": "Open",
        "citizen_report": "Minor puddles along the curb.",
    },
    "demo_heavy_rain": {
        "scenario_name": "Demonstration Scenario – Heavy Rain & Road Accumulation",
        "location_id": "sidi_gaber",
        "rainfall_mm_hr": 35.0,
        "water_level_label": "High",
        "road_status": "Partially blocked",
        "citizen_report": "Water accumulating on a road.",
    },
    "high_severe_storm": {
        "scenario_name": "High Risk – Severe Storm & Blocked Artery",
        "location_id": "raml_station",
        "rainfall_mm_hr": 48.0,
        "water_level_label": "Severe",
        "road_status": "Blocked",
        "citizen_report": "Heavy standing water blocking lanes.",
    },
}
def get_locations():
    return [dict(loc) for loc in ALEXANDRIA_LOCATIONS]

def get_locations_df():
    return pd.DataFrame(ALEXANDRIA_LOCATIONS)

def get_location_by_id(location_id: str):
    normalized = location_id.strip().lower()
    for loc in ALEXANDRIA_LOCATIONS:
        if loc["id"].lower() == normalized:
            return dict(loc)
    return None

def get_location_by_name(name: str):
    normalized = name.strip().lower()
    for loc in ALEXANDRIA_LOCATIONS:
        if loc["name_en"].lower() == normalized or loc["name_ar"] == name.strip():
            return dict(loc)
    return None

def get_sample_scenarios():
    return {key: dict(val) for key, val in SAMPLE_SCENARIOS.items()}