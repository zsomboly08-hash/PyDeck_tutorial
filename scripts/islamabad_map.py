import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    # Import libraries
    import marimo as mo
    import pandas as pd
    import geopandas as gpd
    import osmnx as ox
    import pydeck as pdk

    return ox, pdk


@app.cell
def _(ox):
    # Define the study area
    place = "Islamabad, Pakistan"

    # Download points of interest
    tags = {
        "amenity": True,
        "tourism": True,
        "shop": True
    }

    pois = ox.features_from_place(place, tags)

    print(f"Downloaded features: {len(pois)}")
    pois.head()
    return (pois,)


@app.cell
def _(pois):
    # Convert geometries to representative points
    poi_points = pois.to_crs(epsg=4326).copy()
    poi_points["geometry"] = poi_points.geometry.representative_point()

    # Extract geographic coordinates
    poi_points["longitude"] = poi_points.geometry.x
    poi_points["latitude"] = poi_points.geometry.y

    # Extract feature categories
    poi_points["category"] = (
        poi_points["amenity"]
        .fillna(poi_points["tourism"])
        .fillna(poi_points["shop"])
    )

    # Create a clean dataset
    poi_data = poi_points[
        ["longitude", "latitude", "category", "geometry"]
    ].dropna(subset=["longitude", "latitude"])

    print(f"Processed features: {len(poi_data)}")
    poi_data.head()
    return (poi_data,)


@app.cell
def _(pdk, poi_data):
    # Create a point layer
    point_layer = pdk.Layer(
        "ScatterplotLayer",
        data=poi_data.drop(columns="geometry"),
        get_position="[longitude, latitude]",
        get_fill_color=[220, 70, 50, 180],
        get_radius=60,
        radius_min_pixels=3,
        radius_max_pixels=8,
        pickable=True,
    )

    # Set the initial map view
    view_state = pdk.ViewState(
        latitude=33.6844,
        longitude=73.0479,
        zoom=11,
        pitch=0,
        bearing=0,
    )

    # Create the interactive map
    deck = pdk.Deck(
        layers=[point_layer],
        initial_view_state=view_state,
        map_style="https://basemaps.cartocdn.com/gl/positron-gl-style/style.json",
        tooltip={"text": "Category: {category}"},
    )

    deck
    return (point_layer,)


@app.cell
def _(pdk, poi_data):
    # Create a 3D hexagon layer
    hexagon_layer = pdk.Layer(
        "HexagonLayer",
        data=poi_data.drop(columns="geometry"),
        get_position="[longitude, latitude]",
        radius=500,
        elevation_scale=25,
        elevation_range=[0, 3000],
        extruded=True,
        coverage=0.8,
        pickable=True,
        auto_highlight=True,
    )

    # Configure the map view
    view_state_3d = pdk.ViewState(
        latitude=33.6844,
        longitude=73.0479,
        zoom=11,
        pitch=45,
        bearing=0,
    )

    # Render the 3D visualization
    deck_3d = pdk.Deck(
        layers=[hexagon_layer],
        initial_view_state=view_state_3d,
        map_style="https://basemaps.cartocdn.com/gl/positron-gl-style/style.json",
        tooltip={"text": "Number of POIs: {elevationValue}"},
    )

    deck_3d
    return deck_3d, hexagon_layer, view_state_3d


@app.cell
def _(deck_3d):
    from pathlib import Path

    # Create the output directory
    output_dir = Path("../output")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Export the interactive map
    deck_3d.to_html(
        str(output_dir / "islamabad_3d_map.html"),
        open_browser=False
    )

    print("3D map exported successfully!")
    return Path, output_dir


@app.cell
def _(hexagon_layer, pdk, point_layer, view_state_3d):
    # Combine multiple visualization layers

    comparison_deck = pdk.Deck(
        layers=[
            point_layer,
            hexagon_layer
        ],
        initial_view_state=view_state_3d,
        map_style="https://basemaps.cartocdn.com/gl/positron-gl-style/style.json",
        tooltip=True
    )

    comparison_deck
    return


@app.cell
def _(hexagon_layer, pdk):
    # Configure the interactive map view
    custom_view = pdk.ViewState(
        latitude=33.6844,
        longitude=73.0479,
        zoom=11,
        pitch=60,
        bearing=30
    )

    # Create the customized map
    interactive_deck = pdk.Deck(
        layers=[hexagon_layer],
        initial_view_state=custom_view,
        map_style="https://basemaps.cartocdn.com/gl/positron-gl-style/style.json",
        tooltip={"text": "POI density"}
    )

    interactive_deck
    return


@app.cell
def _(Path, hexagon_layer, output_dir, pdk, point_layer, view_state_3d):
    # Create the output directory
    final_output_dir = Path("../output")
    final_output_dir.mkdir(parents=True, exist_ok=True)

    # Create the final visualization
    final_deck = pdk.Deck(
        layers=[
            point_layer,
            hexagon_layer
        ],
        initial_view_state=view_state_3d,
        map_style="https://basemaps.cartocdn.com/gl/positron-gl-style/style.json",
        tooltip=True
    )

    # Export the map
    final_deck.to_html(
        str(output_dir / "islamabad_3d_map.html"),
        open_browser=False
    )

    print("Final interactive map exported successfully!")
    return


if __name__ == "__main__":
    app.run()
