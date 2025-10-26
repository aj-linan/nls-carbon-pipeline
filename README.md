# Ecosystem Carbon Analysis - Northern Lake States

**Author:** Albert Jakob Liñán Maho

## Overview

This project analyzes total ecosystem carbon stocks across Michigan, Wisconsin, and Minnesota at the county level. It processes the National Forest Carbon Monitoring System's 2020 raster data (30m resolution) and aggregates values by county to identify spatial patterns in carbon distribution.

## Project Structure
```
vizzuality-data-challenge/
├── data/
│   ├── processed/                     # Pipeline outputs
│   │   ├── nls_carbon_results.csv
│   │   └── nls_carbon_results.gpkg
│   └── raw/                           # Source data
│       ├── NLS_TotalEcosystemCarbon2020.tif
│       └── tl_2024_us_county.*
├── examples/
│   └── query_results.py               # Example SQL queries
├── notebooks/
│   ├── eda.ipynb                      # Exploratory analysis
│   └── result-visualization.ipynb     # Maps and visualizations
├── src/
│   ├── config.py                      # Project constants
│   ├── data_processor.py              # Core processing logic
│   ├── db_manager.py                  # File I/O operations
│   └── run_pipeline.py                # Main execution script
├── INSTRUCTIONS.txt                   # Data download guide
├── requirements.txt
└── README.md
```

## Data Sources

**Carbon Raster**
- National Forest Carbon Monitoring System (2020)
- Source: [Download from USFS Box](https://usfs-public.box.com/shared/static/v861gwms9fq68sitl0r3vs2v3moxeu9x.zip)
- File: Data/NLS/`NLS_TotalEcosystemCarbon2020.tif`
- 30m resolution GeoTIFF
- Units: Mg CO2e/acre
- CRS: Albers Equal Area (EPSG:5070)

**County Boundaries**
- [TIGER/Line Shapefile 2024](https://catalog.data.gov/dataset/tiger-line-shapefile-current-nation-u-s-county-and-equivalent-entities)
- U.S. Census Bureau

## Quick Start

### Setup
```bash
# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Prepare Data

For detailed instructions on how to download and prepare the required data files, please check the `INSTRUCTIONS.txt` file in the root directory.

In summary, you need to place your data files in these locations:
- `data/raw/NLS_TotalEcosystemCarbon2020.tif`
- `data/raw/tl_2024_us_county.*` (all shapefile components)

### Run Pipeline
```bash
# Default: saves GPKG
python src/run_pipeline.py

# Or specify output format explicitly
python src/run_pipeline.py --output GPKG
python src/run_pipeline.py --output CSV
```

This will:
1. Filter counties to MI, WI, MN
2. Calculate zonal statistics from the carbon raster
3. Convert units (CO2e → C, per-acre → per-pixel(total mass))
4. Save results to `data/processed/`

## Output Files

- **nls_carbon_results.gpkg** — Spatial database with county geometries (242 rows)
- **nls_carbon_results.csv** — Tabular export for analysis

Both files contain:
- County identifiers (FIPS, name, state)
- Total carbon mass (Mg C and Mg CO2e)

### Database Schema

The GeoPackage contains the following fields:

| Field | Type | Description |
|-------|------|-------------|
| fid | INTEGER | Feature ID |
| geom | POLYGON | County geometry |
| county_fips | TEXT | County FIPS code |
| county_name | TEXT | County name |
| state_fips | TEXT | State FIPS code |
| state_name | TEXT | State name |
| total_carbon_co2e_mg | REAL | Total carbon as CO2 equivalent (Mg) |
| total_carbon_mg | REAL | Total carbon mass (Mg) |

Total records: 242 counties across Michigan, Wisconsin, and Minnesota

## Querying Results

The GeoPackage is an SQLite database that can be queried with standard SQL tools or opened in GIS software.

### Option 1: SQL queries
```bash
sqlite3 data/processed/nls_carbon_results.gpkg
```
```sql
-- totals by state
select state_name, sum(total_carbon_mg) from nls_carbon_data group by state_name;

-- top counties
select state_name, county_name, total_carbon_mg from nls_carbon_data 
order by total_carbon_mg desc limit 10;

-- specific state
select county_name, total_carbon_mg from nls_carbon_data 
where state_name = 'Michigan' order by total_carbon_mg desc;
```

### Option 2: Python script

Run the example queries:
```bash
python examples/query_results.py
```

Or query directly with pandas:
```python
import sqlite3
import pandas as pd

conn = sqlite3.connect('data/processed/nls_carbon_results.gpkg')
df = pd.read_sql('select * from nls_carbon_data', conn)
conn.close()
```

### Option 3: GIS software

Open `nls_carbon_results.gpkg` directly in:
- QGIS
- ArcGIS
- Any GeoPackage-compatible GIS tool

## Analysis Notebooks

**eda.ipynb** — Initial data exploration and quality checks

**result-visualization.ipynb** — Interactive maps showing county-level carbon distribution

Run with: `jupyter notebook notebooks/`

## Technical Notes

### Coordinate Systems
- Input raster: EPSG:5070 (Albers Equal Area)
- County boundaries: EPSG:4269 (NAD83) → reprojected to 5070

### Processing Details
- **Zonal statistics**: Sum of pixel values per county polygon
- **Unit conversions**: 
  - Pixel area: 900 m² → 0.222 acres
  - CO2e to C: multiply by 12/44 (molecular mass ratio)
- **NoData handling**: Raster value 65535 excluded from calculations

### Known Issues
- Counties outside raster extent show zero carbon values
- Very small polygons may have precision issues due to 30m resolution

## Dependencies

See `requirements.txt` for the complete list. Main packages:
- **Spatial**: geopandas, rasterio, rasterstats
- **Data**: pandas, numpy
- **Visualization**: matplotlib, folium
- **Environment**: jupyter
