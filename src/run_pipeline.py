import os
import argparse
from data_processor import process_carbon_data 
from db_manager import save_to_gpkg, save_to_csv

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(PROJECT_ROOT)
OUTPUT_DIR = os.path.join(BASE_DIR, 'data', 'processed')
GPKG_PATH = os.path.join(OUTPUT_DIR, 'nls_carbon_results.gpkg')
CSV_PATH = os.path.join(OUTPUT_DIR, 'nls_carbon_results.csv')


def main():
    """Run carbon data processing and save results."""
    parser = argparse.ArgumentParser(description="Process NLS carbon data")
    parser.add_argument('--output', choices=['GPKG', 'CSV'], default='GPKG',
                       help="Output format (default: GPKG)")
    args = parser.parse_args()
    
    print(f"Running pipeline with {args.output} output...")
    
    # Process data
    gdf = process_carbon_data()
    if gdf is None:
        print("Processing failed")
        return
    
    # Save results
    try:
        if args.output == 'GPKG':
            save_to_gpkg(gdf, GPKG_PATH)
        else:
            save_to_csv(gdf, CSV_PATH)
        print("Done!")
    except Exception as e:
        print(f"Error saving: {e}")


if __name__ == '__main__':
    main()