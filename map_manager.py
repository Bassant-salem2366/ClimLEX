
import folium


def create_map(locations):

    alexandria_map = folium.Map(
        location=[31.2001, 29.9187],
        zoom_start=12
    )

    for location in locations:

        folium.Marker(
            location=[
                location["lat"],
                location["lon"]
            ],
            popup=location["name_en"],
            tooltip=location["name_en"],
            icon=folium.Icon(color="red",icon ="info-sign")
        ).add_to(alexandria_map)

    return alexandria_map
