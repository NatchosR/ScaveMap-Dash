"""
Styled Dash DataTable for the Tree Visualization Dashboard.

Main function: `create_filtered_table()` — creates a DataTable with:
- Styled rows by type/status (colors: Production=green, Support=light green, Monoculture=khaki)
- Hidden columns: fid, plant_id, lon, lat, dot_color, dot_size, Source
- Renamed column: 'name' → 'land'
- Formatted dates: planted_date, date_status_observation, date_measurment → 'dd-mm-yyyy'
- Column order: tree_uid, binomial_name, species_name_en, variety_vo, strata, type, plant_id, planted_date, status, date_status_observation, zone_id, land, study_samp, height_cm, dac_mm, date_measurment
- Scrollable vertically (no pagination)

Used in `app.py` to display filtered data.
"""

from dash import dash_table
import pandas as pd

def create_filtered_table(gdf_CavalPROD, gdf_CavalSUPP, gdf_MonoCult):
    """
    Takes filtered GeoDataFrames and returns a styled Dash DataTable component.
    """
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
        combined = pd.concat(dfs_to_concat, ignore_index=True)
    else:
        combined = pd.DataFrame()

    # Drop geometry column if present
    if 'geometry' in combined.columns:
        combined = combined.drop(columns=['geometry'])

    # Rename 'name' to 'land'
    combined.rename(columns={'name': 'land'}, inplace=True)

    # Format date columns to "dd-mm-yyyy"
    date_columns = ['planted_date', 'date_status_observation', 'date_measurement']
    for col in date_columns:
        if col in combined.columns:
            combined[col] = pd.to_datetime(combined[col], errors='coerce').dt.strftime('%d-%m-%Y')

    # Define desired column order
    desired_order = [
        'tree_uid', 'binomial_name', 'species_name_en', 'variety_vo', 'strata', 'type',
        'planted_date', 'status', 'date_status_observation', 'zone_id', 'land',
        'study_samp', 'height_cm', 'dac_mm', 'date_measurement'
    ]

    # Keep only columns that exist in the DataFrame
    existing_columns = [col for col in desired_order if col in combined.columns]

    # Reorder columns
    combined = combined[existing_columns]

    # Define row styles based on type and status
    style_data_conditional = []

    # Highlight rows by type
    style_data_conditional.extend([
        {
            'if': {'filter_query': '{type} = "MonoCult"'},
            'backgroundColor': '#BDB76B',  # Monoculture
            'color': 'black'
        },
        {
            'if': {'filter_query': '{type} = "CavalSUPP"'},
            'backgroundColor': '#90EE90',  # Support
            'color': 'black'
        },
        {
            'if': {'filter_query': '{type} = "CavalPROD"'},
            'backgroundColor': '#228B22',  # Production (default) — will be overridden by status
            'color': 'white'
        },
    ])

    # Override for CavalPROD by status
    style_data_conditional.extend([
        {
            'if': {
                'filter_query': '{type} = "CavalPROD" && {status} = "ALIVE"',
                'column_id': 'status'
            },
            'backgroundColor': '#228B22',
            'color': 'white'
        },
        {
            'if': {
                'filter_query': '{type} = "CavalPROD" && {status} = "DEAD"',
                'column_id': 'status'
            },
            'backgroundColor': '#FF0000',
            'color': 'white'
        },
        {
            'if': {
                'filter_query': '{type} = "CavalPROD" && {status} = "STRESSED"',
                'column_id': 'status'
            },
            'backgroundColor': '#D3D3D3',
            'color': 'black'
        },
        {
            'if': {
                'filter_query': '{type} = "CavalPROD" && {status} = "UNKNOWN"',
                'column_id': 'status'
            },
            'backgroundColor': '#0000FF',
            'color': 'white'
        },
    ])

    # Hide unwanted columns (if they exist)
    hidden_columns = ['fid', 'plant_id', 'lon', 'lat', 'dot_color', 'dot_size', 'Source']
    hidden_columns = [col for col in hidden_columns if col in combined.columns]

    # Define columns for DataTable
    columns = [
        {"name": col, "id": col, "hideable": True} for col in combined.columns
    ]

    # Make hidden columns actually hidden
    for col in hidden_columns:
        for c in columns:
            if c['id'] == col:
                c['hideable'] = 'last'  # or True — but Dash DataTable doesn't support hiding via `hideable` in all versions
                # Instead, we'll filter them out of `columns` — but better to use `style_data_conditional` to hide visually

    # ✅ Better: Filter columns to show only desired ones (we already reordered)
    # We'll keep all columns in `columns`, but hide unwanted ones via `style_data_conditional` — or remove them

    # Actually, let's remove hidden columns from `columns` — cleaner
    columns = [
        {"name": col, "id": col} for col in combined.columns if col not in hidden_columns
    ]

    # Make table scrollable vertically
    style_table = {
        'height': '600px',
        'overflowY': 'auto',
        'overflowX': 'auto'
    }

    # Return styled DataTable
    return dash_table.DataTable(
        data=combined.to_dict('records'),
        columns=columns,
        style_table=style_table,
        sort_action='native',
        filter_action='native',
        style_data_conditional=style_data_conditional,
        # Optional: style_header, style_cell, etc.
        style_header={
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight': 'bold',
            'position': 'sticky',  # ← Keep header visible
            'top': 0,            # ← Stick to top
            'zIndex': 100       # ← Ensure it’s above rows
        },
        style_cell={
            'padding': '5px',
            'textAlign': 'left',
            'minWidth': '100px',
            'maxWidth': '200px',
            'width': '150px',
            'whiteSpace': 'normal',  # ← Allow text wrapping
            'height': 'auto'      # ← Let rows auto-height
        },
        # Optional: make columns resizable
        # editable=True,
        # column_selectable="single",
        # row_selectable="single",
    )