import geopandas as gpd
from rasterstats import zonal_stats
import os 

# Constant imports from config.py
from config import (
    CARBON_RASTER_PATH, COUNTY_BOUNDARIES_PATH, TARGET_CRS, STATE_NAMES,
    STATE_FPS, NODATA_VALUE, PIXEL_ACRE_FRACTION, CO2E_TO_C_RATIO
)

def load_filter_and_reproject():
    """
    Loads the county shapefile, filters it to the target NLS states (MI, WI, MN), 
    and reprojects the GeoDataFrame to the required TARGET_CRS (EPSG:5070).
    
    Returns:
        gpd.GeoDataFrame: Filtered and reprojected GeoDataFrame.
    """
    print("Step 1: Loading, filtering, and reprojecting county boundaries...")
    
    if not os.path.exists(COUNTY_BOUNDARIES_PATH):
        raise FileNotFoundError(f"County boundary file not found at: {COUNTY_BOUNDARIES_PATH}")

    # Load Data
    counties_gdf = gpd.read_file(COUNTY_BOUNDARIES_PATH)
    counties_gdf['STATEFP'] = counties_gdf['STATEFP'].astype(str)
    
    # Filter using the defined FIPS codes (STATE_FPS)
    nls_counties = counties_gdf[counties_gdf['STATEFP'].isin(STATE_FPS)].copy()
    
    if nls_counties.empty:
        raise ValueError(f"No counties found for the FIPS codes {STATE_FPS}.")
        
    print(f"   -> Loaded and filtered {len(nls_counties)} counties.")

    # Reprojection: 
    print(f"   -> Reprojecting vector data to raster's CRS ({TARGET_CRS})...")
    nls_counties_albers = nls_counties.to_crs(TARGET_CRS)
    
    return nls_counties_albers


def calculate_raw_sums(nls_counties_gdf):
    """
    Calculates the raw sum of carbon pixel density values (Mg CO2e/acre) 
    within each county polygon using zonal statistics.
    """
    import os
    import pandas as pd
    from rasterstats import zonal_stats

    print("Step 2: Calculating Zonal Statistics (Raw Sum of Densities)...")

    if not os.path.exists(CARBON_RASTER_PATH):
        raise FileNotFoundError(f"Carbon raster file not found at: {CARBON_RASTER_PATH}")

    nls_counties_gdf = nls_counties_gdf.reset_index(drop=True)
    zs_results = zonal_stats(
        vectors=nls_counties_gdf,
        raster=CARBON_RASTER_PATH,
        stats=['sum'],
        nodata=NODATA_VALUE,
        all_touched=False
    )

    zs_df = pd.DataFrame(zs_results)
    if 'sum' in zs_df.columns:
        nls_counties_gdf['raw_sum_co2e_per_acre'] = zs_df['sum'].fillna(0)
    else:
        nls_counties_gdf['raw_sum_co2e_per_acre'] = 0

    return nls_counties_gdf



def apply_all_conversions(nls_counties_gdf):
    """
    Applies the area and molecular mass conversions to calculate both final output columns:
    1. total_carbon_co2e_mg (Total Mass in Mg CO2e)
    2. total_carbon_mg (Total Mass in Mg C)
    
    Returns:
        gpd.GeoDataFrame: The final GeoDataFrame with all result columns and geometry.
    """
    print("Step 3: Applying Area & Mass Conversions (Mg CO2e and Mg C)...")

    # CALCULATE TOTAL CO2e MASS (Reference Column) ---

    # Result Column 1: Total Carbon Mass (Mg CO2e)
    nls_counties_gdf['total_carbon_co2e_mg'] = (
        nls_counties_gdf['raw_sum_co2e_per_acre'] * PIXEL_ACRE_FRACTION
    )

    # CALCULATE CARBON EQUIVALENT (Mg C) ---
    
    # Result Column 2: Total Carbon Mass (Mg C)
    nls_counties_gdf['total_carbon_mg'] = (
        nls_counties_gdf['total_carbon_co2e_mg'] * CO2E_TO_C_RATIO
    )
    
    # Create the mapping dictionary by zipping the FIPS codes and state names
    fips_to_state_name_map = dict(zip(STATE_FPS, STATE_NAMES))
    
    # Add the 'state_name' column using the FIPS code column ('STATEFP')
    nls_counties_gdf['state_name'] = nls_counties_gdf['STATEFP'].map(fips_to_state_name_map)
    
    # Rename columns using the correct input fields: STATEFP, COUNTYFP, NAME
    final_gdf = nls_counties_gdf.rename(columns={
        'STATEFP': 'state_fips',
        'NAME': 'county_name', 
        'COUNTYFP': 'county_fips' 
    })
    
    # Select only the required columns, INCLUDING 'geometry'
    final_gdf = final_gdf[[
        'county_fips', 'county_name', 'state_fips', 'state_name',
        'total_carbon_co2e_mg', 'total_carbon_mg', 'geometry', 
    ]]
    
    # Rounding for clarity
    final_gdf['total_carbon_co2e_mg'] = final_gdf['total_carbon_co2e_mg'].round(2)
    final_gdf['total_carbon_mg'] = final_gdf['total_carbon_mg'].round(2)
    
    return final_gdf


def process_carbon_data():
    """
    Main orchestration function that runs the entire data processor pipeline sequentially.
    
    """
    print("--- Starting Carbon Data Processing Pipeline (Modular & Spatial) ---")
    
    try:
        # 1. Load and prepare spatial data
        nls_counties_gdf = load_filter_and_reproject()
        
        # 2. Calculate raw sums
        nls_counties_gdf = calculate_raw_sums(nls_counties_gdf)
            
        # 3. Apply conversions and finalize output columns (keeping geometry)
        final_gdf = apply_all_conversions(nls_counties_gdf)
        
        print("\n--- Data processing successful. Data ready for spatial database loading. ---")
        return final_gdf
        
    except (FileNotFoundError, ValueError) as e:
        print(f"CRITICAL ERROR: {e}")
        return None
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return None


if __name__ == '__main__':
    
    # Run the function and save the file
    processed_gdf = process_carbon_data()
    
    if processed_gdf is not None:
        print("\nProcessed Data Head (Preview):")
        print(processed_gdf[['county_fips', 'county_name', 'total_carbon_co2e_mg', 'total_carbon_mg']].head())
        print(f"Total rows processed: {len(processed_gdf)}")
        print(f"Final object is a GeoDataFrame with CRS: {processed_gdf.crs}")