"""
Data loading and preprocessing for the Tree Visualization Dashboard.

Functions:
- load_tree_geojson() → loads tree data, splits into CavalPROD, CavalSUPP, MonoCult
- load_land_geojson() → loads land polygons
- load_soil_geojson() → loads soil zones

All data is loaded once at module level (global variables) — for performance.
Data is cleaned (lat/lon extracted, study_samp boolean, etc.).
"""

import geopandas as gpd

# Cache for data — not global variables
_data_cache = None

def load_data_once():
    """Load data once and cache it. Returns (gdf_CavalPROD, gdf_CavalSUPP, gdf_MonoCult, gdf_land_poly, gdf_soil)"""
    global _data_cache
    if _data_cache is not None:
        return _data_cache

    print("Loading data for the first time...")

    # 1. TREE
    gdf_tree = gpd.read_file("data/tree_data_with_land&soil_4326.geojson")

    # Extract lat/lon from geometry
    gdf_tree['lon'] = gdf_tree.geometry.x
    gdf_tree['lat'] = gdf_tree.geometry.y

    # Data cleaning
    gdf_tree['study_samp'] = gdf_tree['study_samp'].notna()

    # Split into 3 layers
    gdf_CavalPROD = gdf_tree[gdf_tree['type'].str.contains('CavalPROD', na=False)].copy()
    gdf_CavalSUPP = gdf_tree[gdf_tree['type'].str.contains('CavalSUPP', na=False)].copy()
    gdf_MonoCult = gdf_tree[gdf_tree['type'].str.contains('MonoCult', na=False)].copy()

    # 2. LAND
    gdf_land = gpd.read_file("data/land_4326.geojson")

    # Add column with list of coordinate tuples for each geometry
    def extract_coords(geom):
        coords = []
        if geom.geom_type == 'Polygon':
            coords = list(geom.exterior.coords)
        elif geom.geom_type == 'MultiPolygon':
            for poly in geom.geoms:
                coords.extend(list(poly.exterior.coords))
        return [(coord[0], coord[1]) for coord in coords]

    gdf_land['coords_list'] = gdf_land.geometry.apply(extract_coords)

    # 3. SOIL
    gdf_soil = gpd.read_file("data/soil_zone_4326.geojson")

    # Add column with list of coordinate tuples for each geometry
    def extract_coords(geom):
        coords = []
        if geom.geom_type == 'Polygon':
            coords = list(geom.exterior.coords)
        elif geom.geom_type == 'MultiPolygon':
            for poly in geom.geoms:
                coords.extend(list(poly.exterior.coords))
        return [(coord[0], coord[1]) for coord in coords]

    gdf_soil['coords_list'] = gdf_soil.geometry.apply(extract_coords)

    # Drop geometry column — we don't need it for Plotly
    gdf_CavalPROD = gdf_CavalPROD.drop(columns=['geometry'], errors='ignore')
    gdf_CavalSUPP = gdf_CavalSUPP.drop(columns=['geometry'], errors='ignore')
    gdf_MonoCult = gdf_MonoCult.drop(columns=['geometry'], errors='ignore')
    gdf_land = gdf_land.drop(columns=['geometry'], errors='ignore')
    gdf_soil = gdf_soil.drop(columns=['geometry'], errors='ignore')

    _data_cache = (gdf_CavalPROD, gdf_CavalSUPP, gdf_MonoCult, gdf_land, gdf_soil)
    print("Data loaded successfully.")
    return _data_cache

# Optional: expose data as properties for backward compatibility
def get_data():
    """Return all data as a tuple — for backward compatibility"""
    return load_data_once()

# Optional: expose individual DataFrames
def get_CavalPROD():
    return load_data_once()[0]

def get_CavalSUPP():
    return load_data_once()[1]

def get_MonoCult():
    return load_data_once()[2]

def get_land_poly():
    return load_data_once()[3]

def get_soil():
    return load_data_once()[4]


### BaseMap with environmental variables
from dotenv import load_dotenv
import os
#LOAD MAP TOKEN
load_dotenv()
access_token = os.getenv('access_token')
BASEMAPS = {
"OpenStreetMap": f"https://api.maptiler.com/maps/basic-v2/style.json?key={access_token}",
"Satellite": f"https://api.maptiler.com/maps/hybrid/style.json?key={access_token}",
"Dark": f"https://api.maptiler.com/maps/darkmatter/style.json?key={access_token}"
}