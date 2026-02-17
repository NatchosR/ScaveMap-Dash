"""
Main Dash application for the Tree Visualization Dashboard.

This file defines the app layout, callbacks, and integrates all components.
It uses:
- Dash + Bootstrap for UI
- Plotly for maps
- Pandas/Geopandas for data
- Custom components from `components.py`

Deployment: Designed for Plotly Cloud — uses `Procfile` and `requirements.txt`
"""

import dash
from dash import dcc, html, callback_context, callback, Input, Output, State
import dash_bootstrap_components as dbc

import sys
import io

# Set default encoding to UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

#import modules
from data_loader import BASEMAPS
from update_map import update_map_with_data
from table import create_filtered_table
import components as cmp 

# STARTUP Dash APP
app = dash.Dash(__name__, external_stylesheets=[
    dbc.themes.BOOTSTRAP,
    "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css"  # ← Font Awesome
])
# ----- APP LAYOUT ----- #

app.layout = dbc.Container([
    # Store filtered dat
    dcc.Store(id='filtered-data-store', data={}),

    # Store to save map view
    dcc.Store(id='map-view', data={
    'center': {'lat': 40.926815, 'lon': -7.118474},
    'zoom': 14}),

    # Title + BASEMAP + Soil Zone Hide
    dbc.Row([
        dbc.Col([
            html.H1("Tree Visualization Dashboard", className="mb-4"),
        ], width=7),  # ← 8/12 on desktop, 12/12 on mobile

        dbc.Col([
            html.Div([
                cmp.create_hide_soil_checkbox(),
                cmp.create_BASEMAP_dropdown()
            ], style={
                'padding': '10px',
                'backgroundColor': '#f8f9fa',
                'border': '1px solid #dee2e6',
                'borderRadius': '5px',
                'width': '100%',
                'marginBottom': '10px'
            })
        ], width=5),  # ← 4/12 on desktop, 12/12 on mobile
    ], className="g-2"),

    # TREE count
    cmp.create_tree_count_display(),

    # MAP
    html.Div([
        dcc.Graph(
            id="map-graph",
            figure={},  # ← empty at startup
            config={'scrollZoom': True, 'modeBarButtonsToAdd': ['select2d', 'lasso2d']}
        ),
    ], className="mb-2"),

    # 2nd set of filters: type, strata, soil_zone, ...
    dbc.Row([
        dbc.Col([
            cmp.create_type_dropdown(),
            # Group strata + status in one container
            html.Div([
                cmp.create_strata_checklist(),
                cmp.create_status_checklist(),
            ], style={
                'padding': '10px',
                'backgroundColor': '#f8f9fa',
                'border': '1px solid #dee2e6',
                'borderRadius': '5px',
                'width': '100%',
                'marginBottom': '10px'
            }),
            cmp.create_soilzone_checklist(),
            html.Div([
                dbc.Button(
                    id='reset-filters',
                    children='Reset All Filters',
                    className='btn btn-outline mt-3',
                    style={'width': '100%'}
                )
            ], className="mb-4"),
        ], width={'size': 6, 'xs': 12}),  # ← 6/12 on desktop, 12/12 on mobile

        dbc.Col([
            # Study Sample filter
            cmp.create_study_checkboxes(),
            # Grouped dropdowns: Prod Species + Variety + Supp Species
            html.Div([
                html.Div([
                    cmp.create_prod_species_dropdown(),
                    cmp.create_variety_dropdown(),
                    cmp.create_supp_species_dropdown(),
                ], style={
                    'padding': '10px',
                    'backgroundColor': '#f8f9fa',
                    'border': '1px solid #dee2e6',
                    'borderRadius': '5px',
                    'width': '100%'
                })
            ], style={'marginBottom': '10px'}),
            # Search by tree_UID
            cmp.create_search_by_UID_comp(),
            # DOWNLOAD data button
            cmp.create_download_data_comp()
        ], width={'size': 6, 'xs': 12}),  # ← 6/12 on desktop, 12/12 on mobile
    ], className="g-2"),

    # TABLE
    dbc.Row([
        html.Div(id='table-component', className="w-100")
    ], className="mt-3")

], fluid=True)

# ----- CALLBACK ----- #

# MAP & FILTER callback
@callback(
    [
    Output('map-graph', 'figure'),
    Output('filtered-data-store', 'data'),
    Output('tree-uid-search', 'value'),
    Output('type-filter', 'value'),
    Output('strata-filter', 'value'),
    Output('status-filter', 'value'),
    Output('study-filter', 'value'),
    Output('prod-species-filter', 'value'),
    Output('supp-species-filter', 'value'),
    Output('varieties-filter', 'value'),
    Output('basemap-selector', 'value'),
    Output('soil-zone-filter', 'value'),
    Output('soil-zone-filter-2', 'value')
    ],
    [
        Input('type-filter', 'value'),
        Input('strata-filter', 'value'),
        Input('status-filter', 'value'),
        Input('study-filter', 'value'),
        Input('prod-species-filter', 'value'),
        Input('supp-species-filter', 'value'),
        Input('varieties-filter', 'value'),
        Input('basemap-selector', 'value'),
        Input('hide-soil-zones', 'value'),
        Input('search-button', 'n_clicks'),
        Input('clear-search-button', 'n_clicks'),
        Input('soil-zone-filter', 'value'),
        Input('soil-zone-filter-2', 'value'),
        Input('reset-filters', 'n_clicks')
    ],
    [
        State('tree-uid-search', 'value'),
        State('map-view', 'data')
    ],
    prevent_initial_call=False  # allow first call to initialize
)
def update_map_and_search(
    selected_types, selected_stratas, selected_statuses, selected_study,
    selected_prod_species, selected_supp_species, selected_varieties,
    selected_basemap, hide_soil_zones, search_clicks, clear_clicks,
    soil_zone_1_values, soil_zone_2_values,
    reset_clicks,
    uid_text, map_view
):
    ctx = callback_context

    # Determine what triggered the callback
    triggered_id = ctx.triggered[0]['prop_id'].split('.')[0] if ctx.triggered else None

    # Handle reset button
    if triggered_id == 'reset-filters':
        # Reset all filters to default
        selected_types = []
        selected_stratas = ['Emergent','High','Medium','Low']
        selected_statuses = ['ALIVE','STRESSED']
        selected_study = 'False'
        selected_prod_species = []
        selected_supp_species = []
        selected_varieties = []
        soil_zone_1_values = []
        soil_zone_2_values = []
        uid_text = ""
        map_view = {'center': {'lat': 40.926815, 'lon': -7.118474}, 'zoom': 14}

    # If clear button was clicked → reset search input and rebuild map without UID filter
    if triggered_id == 'clear-search-button':
        uid_text = ""  # reset search input

    # If search button was clicked → keep uid_text as is (will be used in update_map_with_data)
    elif triggered_id == 'search-button':
        pass  # use current uid_text

    # If any filter or basemap changed → use current uid_text (search remains active if not empty)
    else:
        pass  # use current uid_text

    # Handle first load defaults for selected_types
    if selected_types is None:
        selected_types = []

    # Convert to boolean (this is not a filter, it visually hide the soil zone polygons, the filter stays active)
    hide_soil_zones = 'True' in hide_soil_zones  # ← True if checkbox is checked
    
    # Handle soil zones safely
    selected_soil_zones = []
    if soil_zone_1_values is not None:
        selected_soil_zones.extend(soil_zone_1_values)
    if soil_zone_2_values is not None:
        selected_soil_zones.extend(soil_zone_2_values)
    selected_soil_zones = list(set(selected_soil_zones))  # deduplicate

    # Get filtered data AND figure
    fig, filtered_data, search_applied = update_map_with_data(
        selected_types=selected_types,
        selected_stratas=selected_stratas or [],
        selected_statuses=selected_statuses or [],
        selected_study=selected_study or 'False',
        selected_prod_species=selected_prod_species or [],
        selected_supp_species=selected_supp_species or [],
        selected_varieties=selected_varieties or [],
        base_map=selected_basemap or BASEMAPS['OpenStreetMap'],
        hide_soil_zones=hide_soil_zones,
        map_view=map_view,
        uid_text=uid_text if uid_text else None,
        selected_soil_zones=selected_soil_zones
    )

    # Convert filtered GeoDataFrames to dict (drop geometry)
    def gdf_to_dict(gdf):
        if 'geometry' in gdf.columns:
            gdf = gdf.drop(columns=['geometry'])

        # Convert all object columns to string, and ensure UTF-8 safe
        for col in gdf.select_dtypes(include=['object','string']).columns:
            gdf[col] = gdf[col].astype(str).str.replace('\ufffd', '?')  # ← replace invalid chars

        return gdf.to_dict('records')

    store_data = {
        'CavalPROD': gdf_to_dict(filtered_data['CavalPROD']),
        'CavalSUPP': gdf_to_dict(filtered_data['CavalSUPP']),
        'MonoCult': gdf_to_dict(filtered_data['MonoCult']),
    }

    # Return: map figure, store data, and search input value (reset only on clear), filters to default
    return (
        fig,
        store_data,
        uid_text,
        selected_types,  
        selected_stratas,  
        selected_statuses,  
        selected_study,  
        selected_prod_species,  
        selected_supp_species,  
        selected_varieties,  
        selected_basemap,  
        soil_zone_1_values,  
        soil_zone_2_values  
    )

# --------------------
# TREE COUNT callback
@callback(
    [
        Output('total-trees', 'children'),
        Output('count-CavalPROD', 'children'),
        Output('count-CavalSUPP', 'children'),
        Output('count-MonoCult', 'children')
    ],
    Input('filtered-data-store', 'data')
)
def update_tree_count(store_data):
    if not store_data:
        return "0", "0", "0", "0"

    import pandas as pd

    gdf_CavalPROD = pd.DataFrame(store_data['CavalPROD']) if store_data['CavalPROD'] else pd.DataFrame()
    gdf_CavalSUPP = pd.DataFrame(store_data['CavalSUPP']) if store_data['CavalSUPP'] else pd.DataFrame()
    gdf_MonoCult = pd.DataFrame(store_data['MonoCult']) if store_data['MonoCult'] else pd.DataFrame()

    count_CavalPROD = len(gdf_CavalPROD)
    count_CavalSUPP = len(gdf_CavalSUPP)
    count_MonoCult = len(gdf_MonoCult)
    total = count_CavalPROD + count_CavalSUPP + count_MonoCult

    return str(total), str(count_CavalPROD), str(count_CavalSUPP), str(count_MonoCult)

# --------------
# TABLE callback
@callback(
    Output('table-component', 'children'),
    Input('filtered-data-store', 'data')
)
def update_table_from_store(store_data):
    
    if not store_data:
        return "No data to display"

    # Convert back from dict to DataFrame (optional, but safer)
    import pandas as pd

    gdf_CavalPROD = pd.DataFrame(store_data['CavalPROD']) if store_data['CavalPROD'] else pd.DataFrame()
    gdf_CavalSUPP = pd.DataFrame(store_data['CavalSUPP']) if store_data['CavalSUPP'] else pd.DataFrame()
    gdf_MonoCult = pd.DataFrame(store_data['MonoCult']) if store_data['MonoCult'] else pd.DataFrame()

    # Create table (this returns the dbc.Row with 80%/20% split)
    table = create_filtered_table(gdf_CavalPROD, gdf_CavalSUPP, gdf_MonoCult)

    return table

#-----------------------
# DOWNLOAD DATA callback
@callback(
    Output('download-data', 'data'),
    Input('download-button', 'n_clicks'),
    State('filtered-data-store', 'data'),
    prevent_initial_call=True
)
def download_filtered_data(n_clicks, store_data):
    if not store_data:
        return dash.no_update

    import pandas as pd
    from datetime import datetime

    # Combine all layers into one DataFrame
    gdf_CavalPROD = pd.DataFrame(store_data['CavalPROD']) if store_data['CavalPROD'] else pd.DataFrame()
    gdf_CavalSUPP = pd.DataFrame(store_data['CavalSUPP']) if store_data['CavalSUPP'] else pd.DataFrame()
    gdf_MonoCult = pd.DataFrame(store_data['MonoCult']) if store_data['MonoCult'] else pd.DataFrame()

    # Add a 'type' column to identify the layer
    gdf_CavalPROD['type'] = 'CavalPROD'
    gdf_CavalSUPP['type'] = 'CavalSUPP'
    gdf_MonoCult['type'] = 'MonoCult'

    # Only include non-empty DataFrames
    dfs_to_concat = []
    if not gdf_CavalPROD.empty:
        dfs_to_concat.append(gdf_CavalPROD)
    if not gdf_CavalSUPP.empty:
        dfs_to_concat.append(gdf_CavalSUPP)
    if not gdf_MonoCult.empty:
        dfs_to_concat.append(gdf_MonoCult)

    # Concatenate only non-empty DataFrames
    if dfs_to_concat:
        combined_df = pd.concat(dfs_to_concat, ignore_index=True)
    else:
        combined_df = pd.DataFrame()

    # Exclude unwanted columns
    columns_to_drop = ['fid', 'dot_color', 'dot_size', 'Source']
    columns_to_drop = [col for col in columns_to_drop if col in combined_df.columns]
    combined_df = combined_df.drop(columns=columns_to_drop, errors='ignore')

    # Define desired column order
    desired_order = [
        'tree_uid', 'binomial_name', 'species_name_en', 'variety_vo', 'strata', 'type',
        'plant_id', 'planted_date', 'status', 'date_status_observation', 'zone_id', 'land',
        'study_samp', 'height_cm', 'dac_mm', 'date_measurement', 'lon', 'lat'
    ]

    # Keep only columns that exist in the DataFrame
    existing_columns = [col for col in desired_order if col in combined_df.columns]

    # Reorder columns
    combined_df = combined_df[existing_columns]

    # Generate filename with current date
    today = datetime.now().strftime("%Y%m%d")
    filename = f"filtered_trees_{today}.csv"

    # Generate CSV content
    csv_content = combined_df.to_csv(index=False, encoding='utf-8')

    # Return for download
    return dict(content=csv_content, filename=filename)

# -------------
# VIEW callback
@callback(
    Output('map-view', 'data'),
    Input('map-graph', 'relayoutData'),
    State('map-view', 'data')
)

def save_map_view(relayoutData, current_view):

    # Safety: if not dict, return current view
    if not isinstance(relayoutData, dict):
        return current_view

    # Initialize new view
    new_center = current_view.get('center', {'lat': 40.926815, 'lon': -7.118474})
    new_zoom = current_view.get('zoom', 14)

    # Extract and convert to native Python types
    if 'mapbox.center' in relayoutData:
        center = relayoutData['mapbox.center']
        if isinstance(center, dict) and 'lat' in center and 'lon' in center:
            new_center = {
                'lat': float(center['lat']),  # ← convert numpy.float64 to float
                'lon': float(center['lon'])
            }

    if 'mapbox.zoom' in relayoutData:
        zoom = relayoutData['mapbox.zoom']
        if zoom is not None:
            new_zoom = float(zoom)  # ← convert numpy.float64 to float

    return {
        'center': new_center,
        'zoom': new_zoom
    }


# ----- END ----- #

if __name__ == '__main__':
    app.run(debug=False)