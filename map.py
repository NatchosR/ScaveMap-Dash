"""
Map creation functions for the Tree Visualization Dashboard.

Main function: `create_ScaveMap()` — creates a Plotly map with:
- Tree points (CavalPROD, CavalSUPP, MonoCult)
- Land polygons
- Soil zone polygons
- Custom basemaps (OpenStreetMap, Satellite, Dark)

Uses Mapbox GL styles — supports vector basemaps for labels.
"""

import plotly.graph_objects as go


def create_ScaveMap(gdf_CavalProd, gdf_CavalSUPP, gdf_MonoCult, gdf_land_poly, gdf_soil,
                         base_map=None, hide_soil_zones=False ,center=None, zoom=None):

    # Create empty figure
    fig = go.Figure()

    # === Polygon - Land ===
    if not gdf_land_poly.empty:
        # Define color map for 'type' (customize as needed)
        type_color_map = {
            'monoculture': 'rgba(0,100,0,0.5)',
            'reforest': 'rgba(152,251,152,0.5)',
            'agroforestry': 'rgba(0,139,139,0.5)'
        }
        # Default color if type not in map
        gdf_land_poly['polygon_color'] = gdf_land_poly['type'].map(type_color_map).fillna('#CCCCCC')

        # Iterate over each polygon geometry
        for idx, row in gdf_land_poly.iterrows():
            coords_list = row['coords_list']

            if not coords_list or not isinstance(coords_list, list):
                continue

            # Extract lats and lons
            lats = [coord[1] for coord in coords_list]
            lons = [coord[0] for coord in coords_list]

            # Add polygon trace
            fig.add_trace(go.Scattermapbox(
                lat=lats,
                lon=lons,
                mode='lines',
                fill='toself',
                fillcolor=row['polygon_color'],
                line=dict(color='black', width=1),
                text=f"<b>{row['name']}</b> <br>Type: {row['type']}",
                hoverinfo='text',
                name=row['type'],
                showlegend=False
            ))

            # Add label at centroid — compute from coords_list
            # Calculate centroid as mean of all coordinates
            if coords_list:
                centroid_lon = sum(coord[0] for coord in coords_list) / len(coords_list)
                centroid_lat = sum(coord[1] for coord in coords_list) / len(coords_list)

                fig.add_trace(go.Scattermapbox(
                    lat=[centroid_lat],
                    lon=[centroid_lon],
                    mode='markers+text',
                    marker=dict(size=0, color='rgba(0,0,0,0)'),
                    text=[row['name']],
                    textfont=dict(size=16, color='black', family='Arial'),
                    textposition='top right',
                    showlegend=False,
                    hoverinfo='text',
                    fillcolor='rgba(255,255,255,0.8)'
                ))
            
    # === Polygon - Soil Zone ===
    if not gdf_soil.empty and not hide_soil_zones:
        gdf_soil_sorted = gdf_soil.sort_values('zone_id').reset_index(drop=True)

        for idx, row in gdf_soil_sorted.iterrows():
            coords_list = row['coords_list']

            if not coords_list or not isinstance(coords_list, list):
                continue

            # Extract lats and lons
            lats = [coord[1] for coord in coords_list]
            lons = [coord[0] for coord in coords_list]

            # Add polygon trace
            fig.add_trace(go.Scattermapbox(
                lat=lats,
                lon=lons,
                mode='lines',
                fill='toself',
                fillcolor=row['poly_color'],
                line=dict(color='black', width=1),
                text=f"<b>Zone ID: {row['zone_id']}</b>",
                hoverinfo='text',
                name=row['zone_id'],
                showlegend=False
            ))

            # Add label at centroid — compute from coords_list
            if coords_list:
                centroid_lon = sum(coord[0] for coord in coords_list) / len(coords_list)
                centroid_lat = sum(coord[1] for coord in coords_list) / len(coords_list)

                fig.add_trace(go.Scattermapbox(
                    lat=[centroid_lat],
                    lon=[centroid_lon],
                    mode='markers+text',
                    marker=dict(size=1, color='blue'),
                    text=[row['zone_id']],
                    textfont=dict(size=16, color='black', family='Arial', weight='bold'),
                    textposition='top right',
                    showlegend=False,
                    hoverinfo='skip'
                ))

    # === Layer 1: CavalSUPP ===
    if not gdf_CavalSUPP.empty:
        # Fixed color and size
        fig.add_trace(go.Scattermapbox(
            lat=gdf_CavalSUPP['lat'],
            lon=gdf_CavalSUPP['lon'],
            mode='markers',
            marker=dict(
                size=5,  # fixed size
                color='#90EE90'  # fixed color
                #line=dict(color='black', width=1)
            ),
            text=gdf_CavalSUPP.apply(
                lambda row: f"<b>Support Species</b> <br>Binomial Name: {row['binomial_name']} <br>Planted date: {row['planted_date'].date()} <br>Study Sample: {row['study_samp']}", axis=1
            ),
            hoverinfo='text',
            name='Support Species',
            showlegend=True
        ))


    # === Layer 1: CavalProd ===
    if not gdf_CavalProd.empty:
        # Map status to color
        status_color_map = {
            'ALIVE': '#228B22',
            'DEAD': '#FF0000',
            'STRESSED': '#D3D3D3',
            'UNKNOWN': '#0000FF'
        }
        gdf_CavalProd['dot_color'] = gdf_CavalProd['status'].map(status_color_map).fillna('#0000FF')

        # Map strata to size
        strata_size_map = {
            'Emergent': 25,
            'High': 16,
            'Medium': 14,
            'Low': 10
        }
        gdf_CavalProd['dot_size'] = gdf_CavalProd['strata'].map(strata_size_map).fillna(40)

        for status in gdf_CavalProd['status'].unique():
            df_subset = gdf_CavalProd[gdf_CavalProd['status'] == status]
            fig.add_trace(go.Scattermapbox(
                lat=df_subset['lat'],
                lon=df_subset['lon'],
                mode='markers',
                marker=dict(
                    size=df_subset['dot_size'],
                    color=df_subset['dot_color']
                ),
                text=df_subset.apply(
                    lambda row: (
                        f"<b>Production Species</b> <br>"
                        f"Binomial Name: {row['binomial_name']} <br>"
                        f"Name: {row['species_name_en']} <br>"
                        f"Variety: {row['variety_vo']} <br>"
                        f"Status: {row['status']} <br>"
                        f"Planted date: {row['planted_date'].date()} <br>"
                        f"Strata: {row['strata']}"
                    ), axis=1
                ),
                hoverinfo='text',
                name=str(status),  # ← e.g., "ALIVE", "DEAD"
                showlegend=True   # ← Keep this True
            ))

    # === Layer 3: MonoCult ===
    if not gdf_MonoCult.empty:
        # Map strata to size
        strata_size_map = {
            'Emergent': 25,
            'High': 16,
            'Medium': 14,
            'Low': 10
        }
        gdf_MonoCult['dot_size'] = gdf_MonoCult['strata'].map(strata_size_map).fillna(40)

        fig.add_trace(go.Scattermapbox(
            lat=gdf_MonoCult['lat'],
            lon=gdf_MonoCult['lon'],
            mode='markers',
            marker=dict(
                size=gdf_MonoCult['dot_size'],
                color='#BDB76B'  # fixed color
                #line=dict(color='black', width=1)
            ),
            text=gdf_MonoCult.apply(
                lambda row: f"<b>Monoculture Species</b> <br>Binomial Name: {row['binomial_name']} <br>Name: {row['species_name_en']} <br>Variety: ??? <br>Planted date: ??? <br>Strata: {row['strata']}", axis=1
            ),
            hoverinfo='text',
            name='Monoculture',
            showlegend=True
        ))

    # === Layout ===
    if len(fig.data) == 0:
        fig.add_trace(go.Scattermapbox(
            lat=[center['lat']],
            lon=[center['lon']],
            mode='markers',
            marker=dict(size=0, color='rgba(0,0,0,0)'),
            showlegend=False
        ))
        fig.update_layout(
            annotations=[dict(
                text="No data to display.",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False,
                font=dict(size=16, color="gray")
            )]
        )

    # Update layout
    fig.update_layout(
       mapbox=dict(
           style=base_map,
           center=center,
           zoom=zoom
       ),
       margin={"r": 0, "t": 0, "l": 0, "b": 0},
       height=600,
       legend=dict(
            bgcolor='rgba(255,255,255,0.8)',
            orientation= 'h',
            font=dict(size=12),yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            traceorder="normal"
        ),
       showlegend=True
   )

    return fig

# from utils import load_tree_geojson
# gdf_CavalPROD, gdf_CavalSUPP, gdf_MonoCult = load_tree_geojson('./data/tree_4326.geojson')
# fig = create_map_component(gdf_CavalPROD, gdf_CavalSUPP, gdf_MonoCult)

# fig.show()