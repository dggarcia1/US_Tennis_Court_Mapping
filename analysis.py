import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Data loading + cleaning
us = pd.read_csv("data/tennis_courts.csv")
us = us.iloc[:, 1:]
us = us.iloc[:, :-1]
new_column_names = [
    'address', 'city', 'STATE', 'zip_code', 'type', 
    'count', 'clay', 'wall', 'grass', 'indoor', 'lights', 'proshop', 
    'latitude', 'longitude'
]
us.columns = new_column_names
counties = pd.read_csv('data/counties.csv', encoding='latin1')
latest_counties = counties.sort_values('YEAR').groupby(['STATE', 'COUNTY'], as_index=False).last()
population = latest_counties.iloc[:, :7]



# Create geometry for geospatial analysis
us['geometry'] = us.apply(lambda row: Point(row['longitude'], row['latitude']), axis=1)
courts_gdf = gpd.GeoDataFrame(us, geometry='geometry')
courts_gdf.crs = "EPSG:4326"

# Use a shapefile of US counties
counties = gpd.read_file("data/UScounties/UScounties.shp")
counties = counties.to_crs("EPSG:4326")

# Spatial join to assign courts to counties
courts_in_counties = gpd.sjoin(courts_gdf, counties, how="left", predicate='within')
court_counts = courts_in_counties.groupby('FIPS').size().reset_index(name='num_courts')

# Merge courts count with population
county_data = counties.merge(court_counts, on='FIPS', how='left')

# Convert merge keys to string
county_data['STATE_FIPS'] = county_data['STATE_FIPS'].astype(str)
county_data['CNTY_FIPS'] = county_data['CNTY_FIPS'].astype(str)
population['STATE'] = population['STATE'].astype(str)
population['COUNTY'] = population['COUNTY'].astype(str)

# Merge population
county_data = county_data.merge(
    population[['STATE', 'COUNTY', 'POPESTIMATE']],
    left_on=['STATE_FIPS', 'CNTY_FIPS'],
    right_on=['STATE', 'COUNTY'],
    how='left'
)

# Fill missing courts
county_data['num_courts'] = county_data['num_courts'].fillna(0)

# Calculate courts per 10,000 people
county_data['courts_per_10000'] = county_data['num_courts'] / county_data['POPESTIMATE'] * 10000


# Identify Underserved Counties
threshold_density = county_data['courts_per_10000'].quantile(0.25)  # bottom 25%
threshold_population = county_data['POPESTIMATE'].quantile(0.75)      # top 25%

underserved = county_data[(county_data['courts_per_10000'] <= threshold_density) &
                          (county_data['POPESTIMATE'] >= threshold_population)]
underserved = underserved.sort_values('courts_per_10000')


# VISUALIZATIONS

output_folder = "visualizations"
os.makedirs(output_folder, exist_ok=True)

# Remove counties with 0 courts
counties_nonzero = county_data[county_data['num_courts'] > 0].copy()

counties_nonzero['courts_per_10000'] = (
    counties_nonzero['num_courts'] / counties_nonzero['POPESTIMATE'] * 10000
)

# top 20 underserved counties
top_20 = counties_nonzero.sort_values('courts_per_10000', ascending=True).head(20)
top_20 = top_20[['NAME', 'STATE_NAME', 'POPESTIMATE', 'num_courts', 'courts_per_10000']].rename(
    columns={'NAME': 'county', 'STATE_NAME': 'state', 'POPESTIMATE': 'population'}
)
print("MOST UNDERSERVED COUNTIES")
print(top_20)


# exclude AL and HA
contiguous_counties = counties[~counties['STATE_FIPS'].isin(['02', '15'])]
contiguous_nonzero = counties_nonzero[~counties_nonzero['STATE_FIPS'].isin(['02', '15'])]

# Courts per 10,000 map
fig, ax = plt.subplots(1, 1, figsize=(15, 10))

contiguous_counties.plot(
    color='lightgrey',
    edgecolor='black',
    linewidth=0.2,
    ax=ax
)

contiguous_nonzero.plot(
    column='courts_per_10000',
    ax=ax,
    legend=True,
    cmap='OrRd',
    edgecolor='black',
    linewidth=0.5
)

ax.set_title("Tennis Courts per 10,000 People (Contiguous US)")
ax.axis('off')
plt.savefig(os.path.join(output_folder, "courts_per_10000_map.png"), dpi=300, bbox_inches='tight')
print("Plot 1 saved to visualizations folder")

# Number of courts map
fig, ax = plt.subplots(1, 1, figsize=(15, 10))

contiguous_counties.plot(
    color='lightgrey',
    edgecolor='black',
    linewidth=0.2,
    ax=ax
)

contiguous_nonzero.plot(
    column='num_courts',
    ax=ax,
    legend=True,
    cmap='Greens',
    edgecolor='black',
    linewidth=0.5
)

ax.set_title("Number of Tennis Courts (Contiguous US)")
ax.axis('off')
plt.savefig(os.path.join(output_folder, "num_courts_map.png"), dpi=300, bbox_inches='tight')
print("Plot 2 saved to visualizations folder")
