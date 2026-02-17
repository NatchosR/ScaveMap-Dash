"""
Reusable Dash components for the Tree Visualization Dashboard.

Contains:
- Dropdowns (type, species, variety, etc.)
- Checklists (strata, status, soil zones)
- Buttons (download)
- Tree count display
- Search by UID

All components are styled for desktop and mobile responsiveness.
"""
from dash import dcc, html
import dash_bootstrap_components as dbc

#import module
from utils import get_prod_species_options, get_supp_species_options, get_variety_options
from data_loader import BASEMAPS

# FILTER 1: Checkbox to desactivate the soil zones
def create_hide_soil_checkbox():
    return html.Div([
                html.Label("Soil Zones: ", style={'fontWeight': 'bold', 'width': '150px','display': 'inline-block'}),
                dcc.Checklist(
                    id='hide-soil-zones',
                    options=[{'label': ' Hide', 'value': 'True'}],
                    value=[],  # Default: show soil zones
                    inline=True,
                    style={'width': '100%'}
                )
            ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '5px'})

# FILTER 2: Dropdown menu with BASEMAPS
def create_BASEMAP_dropdown():
    return html.Div([
                html.Label("Map Background: ", style={'fontWeight': 'bold', 'width': '100%','display': 'inline-block'}),
                dcc.Dropdown(
                    id='basemap-selector',
                    options=[
                        {'label': 'OpenStreetMap', 'value': BASEMAPS['OpenStreetMap']},
                        {'label': 'Satellite', 'value': BASEMAPS['Satellite']},
                        {'label': 'Dark', 'value': BASEMAPS['Dark']}
                    ],
                    value=BASEMAPS['OpenStreetMap'],
                    multi=False,
                    clearable=False,
                    style={'width': '100%'}
                )
            ], style={'display': 'flex', 'alignItems': 'left','marginBottom': '5px'})

# FILTER 3: Dropdown menu with TYPE
def create_type_dropdown():
    return html.Div([
                html.Label("Filter by Type:", style={'fontWeight': 'bold', 'display': 'inline-block'}),
                dcc.Dropdown(
                        id='type-filter',
                        options=[
                            {'label': 'Production Species - Cavalete', 'value': 'CavalPROD'},
                            {'label': 'Support Species - Cavalete', 'value': 'CavalSUPP'},
                            {'label': 'Monoculture', 'value': 'MonoCult'}
                        ],
                        value=None,  # Default: show all
                        multi=True,
                        placeholder="Select type(s)...",
                        clearable=True,
                        className="mb-2",
                        style={
                            'width': '100%',  # ← Fill column
                            'fontSize': '14px'  # ← Smaller font for mobile
                        }
                    )
            ], style={
                'display': 'flex',
                'padding': '10px',
                'backgroundColor': '#f8f9fa',
                'border': '1px solid #dee2e6',
                'borderRadius': '5px',
                'width': '100%',  # ← Ensure it fills the column
                'marginBottom': '10px'
            })

# FILTER 4: Checkboxes with STRATA
def create_strata_checklist():
    return html.Div([
                html.Label("Filter by Strata:", style={'fontWeight': 'bold'}),
                dcc.Checklist(
                    id='strata-filter',
                    options=[
                        {'label': html.Span('Emergent', style={'marginRight': '10px', 'display': 'inline-block'}), 'value': 'Emergent'},
                        {'label': html.Span('High', style={'marginRight': '10px', 'display': 'inline-block'}), 'value': 'High'},
                        {'label': html.Span('Medium', style={'marginRight': '10px', 'display': 'inline-block'}), 'value': 'Medium'},
                        {'label': html.Span('Low', style={'marginRight': '10px', 'display': 'inline-block'}), 'value': 'Low'}
                    ],
                    value=['Emergent','High','Medium','Low'],  # Default: show all
                    inline=True,
                    className="mb-2",
                    style={
                        'width': '100%',
                        'fontSize': '14px',
                        'padding': '5px',
                        'display': 'flex',
                        'flexWrap': 'wrap',
                        'alignItems': 'center'
                    }
                )
            ], style={'alignItems': 'flex-start', 'marginBottom': '5px'})

# FILTER 5: Checkboxes with STATUS
def create_status_checklist():
    return html.Div([
                html.Label([
                    html.Span("Filter by Status", style={'fontWeight': 'bold'}),
                    " (only CavalPROD):"
                ]),
                dcc.Checklist(
                    id='status-filter',
                    options=[
                        {'label': html.Span('ALIVE', style={'marginRight': '10px', 'display': 'inline-block'}), 'value': 'ALIVE'},
                        {'label': html.Span('STRESSED', style={'marginRight': '10px', 'display': 'inline-block'}), 'value': 'STRESSED'},
                        {'label': html.Span('DEAD', style={'marginRight': '10px', 'display': 'inline-block'}), 'value': 'DEAD'}
                    ],
                    value=['ALIVE','STRESSED'],  # Default: exclude DEAD
                    inline=True,    
                    className="mb-2",
                    style={
                        'width': '100%',
                        'fontSize': '14px',
                        'padding': '5px',
                        'display': 'flex',
                        'flexWrap': 'wrap',
                        'alignItems': 'center'
                    }
                )
            ], style={'alignItems': 'flex-start', 'marginBottom': '5px'}) 

# FILTER 6: Checkboxes with STUDY SAMPLE
def create_study_checkboxes():
    return html.Div([
        html.Label("Study Sample", style={'fontWeight': 'bold'}),
        dcc.RadioItems(
                id='study-filter',
                options=[
                    {'label': 'NO (show all trees)','value': 'False'},
                    {'label': 'YES (only trees in the study sample)','value': 'True'}
                ],
                value='False',  # Default: show all
                className="mb-2",
                style={
                    'width': '100%',  # ← Fill column
                    'fontSize': '14px',  # ← Smaller font
                    'padding': '1px'
                }
            )
    ], style={'width': '100%','padding': '10px','backgroundColor': '#f8f9fa',
              'border': '1px solid #dee2e6','borderRadius': '5px','marginBottom': '10px'})

# FILTER 7: Dropdown menu with PROD species name
prod_species_options = get_prod_species_options()

def create_prod_species_dropdown():
    return html.Div([
        html.Label("Production Species", style={'fontWeight': 'bold', 'display': 'inline-block'}),
        dcc.Dropdown(
            id='prod-species-filter',
            options=prod_species_options,
            value=None,
            multi=True,
            searchable=True,
            placeholder="Select production species...",
            clearable=True,
            className="mb-2",
            style={
                'width': '100%',  # ← 150px label + 10px margin
                'fontSize': '14px',
                'padding': '1px'
            }
        )
    ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '5px'})


# FILTER 8: 2nd level dropdown menu with PROD variety name
variety_options = get_variety_options()

def create_variety_dropdown():
    return html.Div([
        html.Label("Varieties", style={'display': 'inline-block', 'marginRight':'5px'}),
        dcc.Dropdown(
            id='varieties-filter',
            options=variety_options,
            value=None,
            multi=True,
            searchable=True,
            placeholder="Select varieties...",
            clearable=True,
            className="mb-2",
            style={
                'width': '100%',
                'fontSize': '14px',
                'padding': '1px',
                'padding-left':'2%'
            }
        )
    ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '5px','marginLeft':'5%'})

# FILTER 9: Dropdown menu with SUPP species name
supp_species_options = get_supp_species_options()

def create_supp_species_dropdown():
    return html.Div([
        html.Label("Support Species", style={'fontWeight': 'bold', 'display': 'inline-block'}),
        dcc.Dropdown(
            id='supp-species-filter',
            options=supp_species_options,
            value=None,
            multi=True,
            searchable=True,
            placeholder="Select support species...",
            clearable=True,
            className="mb-2",
            style={
                'width': '100%',
                'fontSize': '14px',
                'padding': '1px'
            }
        )
    ],  style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '5px'})

# FILTER 10: Checklist of Soil Zone
def create_soilzone_checklist():
    return html.Div([
        html.Label("Soil Zone", style={'fontWeight': 'bold'}),
        dbc.Row([
            dbc.Col([
                dbc.Checklist(
                    id='soil-zone-filter',
                    options=[
                        {'label': '1_ENOS', 'value': '1_ENOS'},
                        {'label': '2_ENOU', 'value': '2_ENOU'},
                        {'label': '3_ENOU', 'value': '3_ENOU'},
                        {'label': '4_ENES', 'value': '4_ENES'},
                    ],
                    value=[],
                    inline=False,
                    className="mb-2",
                    style={
                        'padding': '2px',
                        'width': '100%'
                    }
                )
            ], width={'size': 6, 'xs': 12}),  # ← 6/12 on desktop, 12/12 on mobile

            dbc.Col([
                dbc.Checklist(
                    id='soil-zone-filter-2',
                    options=[
                        {'label': '5_ESOU', 'value': '5_ESOU'},
                        {'label': '6_ESOS', 'value': '6_ESOS'},
                        {'label': '7_ESES', 'value': '7_ESES'},
                        {'label': '8_ESEU', 'value': '8_ESEU'},
                    ],
                    value=[],
                    inline=False,
                    className="mb-2",
                    style={
                        'padding': '2px',
                        'width': '100%'
                    }
                )
            ], width={'size': 6, 'xs': 12}),  # ← 6/12 on desktop, 12/12 on mobile
        ], className="g-2"),  # ← Gap between columns
    ], style={
        'marginTop': '10px',
        'padding': '10px',
        'backgroundColor': '#f8f9fa',
        'border': '1px solid #dee2e6',
        'borderRadius': '5px',
        'width': '100%'
    })

# FILTER 10: Search by UNIQUE IDENTIFIER (UID)
def create_search_by_UID_comp():
    return html.Div([
        html.Label([
            html.Span("Search Tree(s) by UID ", style={'fontWeight': 'bold'})
        ]),
        dcc.Textarea(
            id='tree-uid-search',
            placeholder="e.g., PEA_NEM25_R8JG, OLI_FontS_K75R or paste multiple UIDs here...",
            style={
                'width': '100%',
                'height': '60px',
                'marginBottom': '10px',
                'marginTop': '10px',
                'fontSize': '12px',
                'padding': '5px'  # ← Less padding
            }
        ),
        dbc.Row([
            dbc.Col([
                dbc.Button(
                    "Search Trees",
                    id="search-button",
                    color="primary",
                    size="sm",
                    className="me-1"
                )
            ], width={'size': 6, 'xs': 12}),  # ← 6/12 on desktop, 12/12 on mobile

            dbc.Col([
                dbc.Button(
                    "Clear",
                    id="clear-search-button",
                    color="secondary",
                    size="sm"
                )
            ], width={'size': 6, 'xs': 12})  # ← 6/12 on desktop, 12/12 on mobile
        ], className="g-1")  # ← Gap between buttons
    ], style={
        'padding': '10px',
        'backgroundColor': '#f8f9fa',
        'border': '1px solid #dee2e6',
        'borderRadius': '5px',
        'width': '100%'
    })

# TREE COUNT 
def create_tree_count_display():
    """
    Returns a Dash component for tree count display:
    - Total Trees at top
    - 3 categories (Production, Support, Monoculture) horizontally below
    - Header above number, number in bold
    """
    return dbc.Row([
        # Total Trees (bigger, bold)
        dbc.Col([
            html.Div([
                html.Div("Total: ", style={'fontWeight': 'bold', 'fontSize': '20px', 'marginRight': '5px'}),
                html.Div(id='total-trees', children="0", style={'fontWeight': 'bold', 'fontSize': '20px'})
            ], style={
                'padding': '5px',
                'backgroundColor': '#f8f9fa',
                'border': '1px solid #dee2e6',
                'borderRadius': '5px',
                'minWidth': '120px',
                'textAlign': 'center'
            })
        ], width=3, className="mb-2"),

        # Production
        dbc.Col([
            html.Div([
                html.Div("Production: ", style={'fontSize': '20px', 'fontWeight': 'normal', 'marginRight': '5px'}),
                html.Div(id='count-CavalPROD', children="0", style={'fontSize': '20px', 'fontWeight': 'bold', 'color':'#228B22'})
            ], style={
                'padding': '5px',
                'backgroundColor': '#f8f9fa',
                'border': '1px solid #dee2e6',
                'borderRadius': '5px',
                'minWidth': '120px',
                'textAlign': 'center'
            })
        ], width=3, className="mb-2"),

        # Support
        dbc.Col([
            html.Div([
                html.Div("Support: ", style={'fontSize': '20px', 'fontWeight': 'normal', 'marginRight': '5px'}),
                html.Div(id='count-CavalSUPP', children="0", style={'fontSize': '20px', 'fontWeight': 'bold', 'color':'#90EE90'})
            ], style={
                'padding': '5px',
                'backgroundColor': '#f8f9fa',
                'border': '1px solid #dee2e6',
                'borderRadius': '5px',
                'minWidth': '120px',
                'textAlign': 'center'
            })
        ], width=3, className="mb-2"),

        # Monoculture
        dbc.Col([
            html.Div([
                html.Div("Monoculture: ", style={'fontSize': '20px', 'fontWeight': 'normal', 'marginRight': '5px'}),
                html.Div(id='count-MonoCult', children="0", style={'fontSize': '20px', 'fontWeight': 'bold', 'color':'#BDB76B'})
            ], style={
                'padding': '5px',
                'backgroundColor': '#f8f9fa',
                'border': '1px solid #dee2e6',
                'borderRadius': '5px',
                'minWidth': '120px',
                'textAlign': 'center'
            })
        ], width=3, className="mb-2"),
    ], className="g-2")

# DOWNLOAD DATA
def create_download_data_comp():
    return html.Div([
        dcc.Download(id='download-data'),
        #html.Div("Download the current data view:", className="mt-1", style={'fontWeight': 'bold', 'fontSize': '14px'}),
        dbc.Button(
            [html.Span("📥", className="me-2"), html.B("Download Dataset")],
            id='download-button',
            color='secondary',
            className='mt-2',
            style={
                'width': '100%',
                'fontSize': '14px',
                'padding': '8px',
                'backgroundColor': '#6c757d',
                'borderColor': '#6c757d',
                'borderRadius': '5px'
            }
        )
    ], """style={
        'padding': '10px',
        'backgroundColor': '#f8f9fa',
        'border': '1px solid #dee2e6',
        'borderRadius': '5px',
        'width': '100%'}"""
    )