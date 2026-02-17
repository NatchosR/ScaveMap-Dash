# 🌳 Tree Visualization Dashboard

A **Dash + Plotly** dashboard for visualizing tree data — with filters, map, table, and download.

## 🎯 Features

- 🗺 **Interactive Map** with:
  - Tree points (CavalPROD, CavalSUPP, MonoCult)
  - Land polygons
  - Soil zone polygons
  - Basemap options (OpenStreetMap, Satellite, Dark)
- 🎯 **Filters** for:
  - Type, Strata, Status, Study Sample
  - Production/Support Species + Varieties
  - Soil Zones
  - Search by UID
- 📊 **Tree Count Display** — total + breakdown by type
- 📥 **Download Data** — CSV of current filtered view
- 📱 **Responsive** — works on desktop and mobile

## 🚀 Deployment

Deployed to **Plotly Cloud** — uses:
- `Procfile` for gunicorn
- `requirements.txt` for dependencies


## 📁 File Structure
```
tree_dashboard_deploy/ 
├── app.py
├── components.py 
├── data_loader.py  
├── map.py
├── update_map.py
├── utils.py
├── requirements.txt 
├── Procfile
├── .gitignore
├── data/ 
│ ├── tree_4326.geojson 
│ ├── land_4326.geojson 
│ └── soil_zone_4326.geojson 
└── .env 
```

## 🧩 How to Run Locally

1. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   venv\Scripts\activate   # Windows
   ```
2. **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
3. **Run the app:**
    ```bash
    python app.py
    ```
🌐 Access at: http://127.0.0.1:8050


## 🧑‍💻 Maintainers
Nathan Rohrbach — Developer

## 📄 License
```MIT```