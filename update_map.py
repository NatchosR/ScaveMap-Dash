"""
Filtering and map update logic for the Tree Visualization Dashboard.

Main function: `update_map_with_data()` — filters data based on user inputs (type, strata, etc.)
and returns a new figure + filtered data.

Also handles:
- Auto-zoom on search
- Map view preservation
- Soil zone hiding
- Data download

Called by main callback in `app.py`.
"""

import pandas as pd

#import module
from map import create_ScaveMap
from data_loader import get_data

def update_map_with_data(selected_types,
               selected_stratas,
               selected_statuses,
               selected_study, 
               selected_prod_species,
               selected_supp_species,
               selected_varieties,
               base_map,
               hide_soil_zones,
               map_view,
               uid_text=None,
               selected_soil_zones=None):
    
    """
    Main function to filter data and create map.
    If uid_text is provided, applies additional UID filter.
    Returns: (fig, filtered_data, search_applied)
    """

    gdf_CavalPROD, gdf_CavalSUPP, gdf_MonoCult, gdf_land_poly, gdf_soil = get_data()
    
    if not map_view or 'center' not in map_view or 'zoom' not in map_view:
        map_view = {
            'center': {'lat': 40.926815, 'lon': -7.118474},
            'zoom': 14
        }

    # Start with copies of original layers
    filtered_CavalPROD = gdf_CavalPROD.copy()
    filtered_CavalSUPP = gdf_CavalSUPP.copy()
    filtered_MonoCult = gdf_MonoCult.copy()
    filtered_land_poly = gdf_land_poly.copy()
    filtered_soil = gdf_soil.copy()

    # Handle None values
    if selected_types is None:
        selected_types = []
    if selected_stratas is None:
        selected_stratas = []
    if selected_statuses is None:
        selected_statuses = []
    if selected_prod_species is None:
        selected_prod_species = []
    if selected_supp_species is None:
        selected_supp_species = []
    if selected_varieties is None:
        selected_varieties = []

    # === FILTER (dropdown, checklist, ...) === #

    # Filter by type (applies to all layers)
    if selected_types and len(selected_types) > 0:
        if 'CavalPROD' not in selected_types:
            filtered_CavalPROD = filtered_CavalPROD.iloc[0:0]  # empty
        if 'CavalSUPP' not in selected_types:
            filtered_CavalSUPP = filtered_CavalSUPP.iloc[0:0]  # empty
        if 'MonoCult' not in selected_types:
            filtered_MonoCult = filtered_MonoCult.iloc[0:0]  # empty

    # Filter by strata (only applies to CavalPROD and MonoCult)
    if selected_stratas and len(selected_stratas) > 0:
        filtered_CavalPROD = filtered_CavalPROD[filtered_CavalPROD['strata'].isin(selected_stratas)]
        filtered_MonoCult = filtered_MonoCult[filtered_MonoCult['strata'].isin(selected_stratas)]

    # Filter by status (only applies to CavalPROD)
    if selected_statuses and len(selected_statuses) > 0:
        filtered_CavalPROD = filtered_CavalPROD[filtered_CavalPROD['status'].isin(selected_statuses)]

    # Filter for study sample (all dataset)
    if selected_study=='True':
        filtered_CavalPROD = filtered_CavalPROD[filtered_CavalPROD['study_samp']==True]
        filtered_CavalSUPP = filtered_CavalSUPP[filtered_CavalSUPP['study_samp']==True]
        filtered_MonoCult = filtered_MonoCult[filtered_MonoCult['study_samp']==True]

    # Filter by production species (applies to CavalPROD and MonoCult)
    if selected_prod_species and len(selected_prod_species) > 0:
        filtered_CavalPROD = filtered_CavalPROD[filtered_CavalPROD['species_name_en'].isin(selected_prod_species)]
        filtered_MonoCult = filtered_MonoCult[filtered_MonoCult['species_name_en'].isin(selected_prod_species)]

    # Filter by support species (only applies to CavalSUPP)
    if selected_supp_species and len(selected_supp_species) > 0:
        filtered_CavalSUPP = filtered_CavalSUPP[filtered_CavalSUPP['binomial_name'].isin(selected_supp_species)]

    # Filter by variety name (only applies to CavalPROD)
    if selected_varieties and len(selected_varieties) > 0:
        filtered_CavalPROD = filtered_CavalPROD[filtered_CavalPROD['variety_vo'].isin(selected_varieties)]
    
    # For now, assume we receive `selected_soil_zones` as parameter
    if selected_soil_zones and len(selected_soil_zones) > 0:
        filtered_CavalPROD = filtered_CavalPROD[filtered_CavalPROD['zone_id'].isin(selected_soil_zones)]
        filtered_CavalSUPP = filtered_CavalSUPP[filtered_CavalSUPP['zone_id'].isin(selected_soil_zones)]
        filtered_MonoCult = filtered_MonoCult[filtered_MonoCult['zone_id'].isin(selected_soil_zones)]
    
    # === SEARCH BY UID (if provided) === #
    search_applied = False
    if uid_text:
        # Parse UIDs
        uid_list = []
        for line in uid_text.splitlines():
            parts = [p.strip() for p in line.split(',') if p.strip()]
            uid_list.extend(parts)

        if uid_list:
            uid_set = set(uid_list)
            search_applied = True

            if not filtered_CavalPROD.empty:
                filtered_CavalPROD = filtered_CavalPROD[filtered_CavalPROD['tree_uid'].isin(uid_set)]
            if not filtered_CavalSUPP.empty:
                filtered_CavalSUPP = filtered_CavalSUPP[filtered_CavalSUPP['tree_uid'].isin(uid_set)]
            if not filtered_MonoCult.empty:
                filtered_MonoCult = filtered_MonoCult[filtered_MonoCult['tree_uid'].isin(uid_set)]

    fig = create_ScaveMap(
        filtered_CavalPROD,
        filtered_CavalSUPP,
        filtered_MonoCult,
        filtered_land_poly,
        filtered_soil,
        base_map,
        hide_soil_zones,
        center=map_view['center'],
        zoom=map_view['zoom']
    )

    # Auto-zoom if search applied and trees found
    if search_applied:
        # Collect all lat/lon from filtered data
        all_lats = pd.concat([
            filtered_CavalPROD['lat'] if not filtered_CavalPROD.empty else pd.Series(),
            filtered_CavalSUPP['lat'] if not filtered_CavalSUPP.empty else pd.Series(),
            filtered_MonoCult['lat'] if not filtered_MonoCult.empty else pd.Series()
        ]).dropna()

        all_lons = pd.concat([
            filtered_CavalPROD['lon'] if not filtered_CavalPROD.empty else pd.Series(),
            filtered_CavalSUPP['lon'] if not filtered_CavalSUPP.empty else pd.Series(),
            filtered_MonoCult['lon'] if not filtered_MonoCult.empty else pd.Series()
        ]).dropna()

        if len(all_lats) > 0 and len(all_lons) > 0:
            min_lat, max_lat = all_lats.min(), all_lats.max()
            min_lon, max_lon = all_lons.min(), all_lons.max()

            center_lat = (min_lat + max_lat) / 2
            center_lon = (min_lon + max_lon) / 2

            # Adjust zoom based on bounding box width
            bbox_width = max_lon - min_lon
            zoom = 18 if bbox_width < 0.001 else 14

            fig.update_layout(
                mapbox=dict(
                    center=dict(lat=center_lat, lon=center_lon),
                    zoom=zoom
                )
            )
        else:
            # Preserve current view
            fig.update_layout(
                mapbox=dict(
                    center=map_view['center'],
                    zoom=map_view['zoom']
                )
            )

    return fig, {
        'CavalPROD': filtered_CavalPROD,
        'CavalSUPP': filtered_CavalSUPP,
        'MonoCult': filtered_MonoCult
    }, search_applied

