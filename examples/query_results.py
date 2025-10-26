import sqlite3
import pandas as pd

GPKG = 'data/processed/nls_carbon_results.gpkg'

conn = sqlite3.connect(GPKG)

# Total by state
print("Total carbon by state (Mg C):")
query = '''
SELECT state_name, 
       COUNT(*) as counties,
       ROUND(SUM(total_carbon_mg), 2) as carbon_mg
FROM nls_carbon_data 
GROUP BY state_name
ORDER BY total_carbon_mg DESC
'''
print(pd.read_sql(query, conn))
print()

# Top 10 counties
print("Top 10 counties by carbon mass:")
query = '''
SELECT state_name, county_name, 
       ROUND(total_carbon_mg, 2) as carbon_mg
FROM nls_carbon_data 
ORDER BY total_carbon_mg DESC 
LIMIT 10
'''
print(pd.read_sql(query, conn))
print()

# Stats by state
print("Statistics by state:")
query = '''
SELECT state_name,
       ROUND(MIN(total_carbon_mg), 2) as min,
       ROUND(MAX(total_carbon_mg), 2) as max,
       ROUND(AVG(total_carbon_mg), 2) as avg
FROM nls_carbon_data
GROUP BY state_name
'''
print(pd.read_sql(query, conn))

conn.close()