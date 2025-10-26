import os
import geopandas as gpd

def save_to_csv(gdf, output_path):
    """Save GeoDataFrame to CSV (without geometry)."""
    print(f"Saving to CSV: {output_path}")
    try:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        gdf.drop(columns='geometry').to_csv(output_path, index=False)
        print("Saved successfully")
    except Exception as e:
        print(f"Error: {e}")
        raise

def save_to_gpkg(gdf, output_path, layer_name='nls_carbon_data'):
    """Save GeoDataFrame to GeoPackage."""
    print(f"Saving to GPKG: {output_path}")
    try:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        gdf.to_file(output_path, driver='GPKG', layer=layer_name)
        print("Saved successfully")
        print("The GeoPackage can be queried with SQLite or opened in any GIS tool")
    except Exception as e:
        print(f"Error: {e}")
        raise