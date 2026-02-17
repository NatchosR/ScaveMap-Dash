"""
Helper functions for the Tree Visualization Dashboard.

Includes:
- `get_prod_species_options()` → returns sorted production species for dropdown
- `get_supp_species_options()` → for support species
- `get_variety_options()` → for varieties

All functions use data from `data_loader.py` — no I/O.
"""

import pandas as pd

#import module
from data_loader import get_data


def get_prod_species_options():
    """Return sorted list of {'label': str, 'value': str} for production species"""
    
    # Reuse pre-loaded data
    gdf_CavalPROD, _, gdf_MonoCult, _, _ = get_data()

    if gdf_CavalPROD is None or gdf_MonoCult is None:
        raise ValueError("Data not loaded. Call load_data_once() first.")

    # Combine and dedupe
    species_series = pd.concat([
        gdf_CavalPROD['species_name_en'],
        gdf_MonoCult['species_name_en']
    ]).dropna().drop_duplicates()

    if len(species_series) == 0:
        print("No production species found in data.")
        return []

    options = [{'label': s, 'value': s} for s in species_series]
    return sorted(options, key=lambda x: x['label'].lower())


# data_loader.py

def get_supp_species_options():
    """Return sorted list of {'label': str, 'value': str} for support species"""
    _, gdf_CavalSUPP, _, _, _ = get_data()

    if gdf_CavalSUPP is None:
        raise ValueError("Data not loaded. Call load_data_once() first.")

    species_series = gdf_CavalSUPP['binomial_name'].dropna().drop_duplicates()

    if len(species_series) == 0:
        print("No support species found in data.")
        return []

    options = [{'label': s, 'value': s} for s in species_series]
    return sorted(options, key=lambda x: x['label'].lower())


def get_variety_options():
    """Return sorted list of {'label': str, 'value': str} for varieties"""
    gdf_CavalPROD, _, _, _, _ = get_data()

    if gdf_CavalPROD is None:
        raise ValueError("Data not loaded. Call load_data_once() first.")

    variety_series = gdf_CavalPROD['variety_vo'].dropna().drop_duplicates()

    if len(variety_series) == 0:
        print("No varieties found in data.")
        return []

    options = [{'label': s, 'value': s} for s in variety_series]
    return sorted(options, key=lambda x: x['label'].lower())











