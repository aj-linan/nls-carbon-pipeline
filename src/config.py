import os

# Define the base directory structure relative to the project root
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_EXTERNAL_DIR = os.path.join(os.path.dirname(BASE_DIR), 'data', 'raw')

# Input file paths
CARBON_RASTER_PATH = os.path.join(DATA_EXTERNAL_DIR, 'NLS_TotalEcosystemCarbon2020.tif')
COUNTY_BOUNDARIES_PATH = os.path.join(DATA_EXTERNAL_DIR, 'tl_2024_us_county.shp')

# Target Coordinate Reference System (CRS) for all analysis.
# The raster is Albers Conic Equal Area. EPSG:5070 is a robust equivalent for CONUS.
TARGET_CRS = 'EPSG:5070'

# Value representing no data in the raster files
NODATA_VALUE = 65535

# FIPS codes for the required states: Michigan (26), Wisconsin (55), Minnesota (27)
STATE_NAMES = ['Michigan', 'Wisconsin', 'Minnesota']
STATE_FPS = ['26', '55', '27']

# Factor to convert density per acre to total mass per pixel (30m x 30m)
# Rationale: Pixel area (900 m2) / Acre area (4046.86 m2) = 0.222
PIXEL_ACRE_FRACTION = 0.222

# Conversion factor (C:CO2 mass ratio, 12:44). Used to convert Mg CO2e to Mg C.
CO2E_TO_C_RATIO = 12/44
