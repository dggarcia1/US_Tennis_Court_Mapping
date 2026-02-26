# U.S. Tennis Courts Geospatial Analysis

This project analyzes the distribution of tennis courts across U.S. counties, identifies underserved areas, and visualizes court density and counts using geospatial data.

## Project Overview

The goal of this project is to combine tennis court data with U.S. county population data to:  

- Count the number of tennis courts per county  
- Calculate tennis courts per 10,000 residents  
- Identify counties that are underserved in terms of tennis court access  
- Visualize court distribution and density on maps for the contiguous U.S.

## Data Sources

- **Tennis Courts Data**: `tennis_courts.csv`  
  Includes court locations, type, surface, and amenities. 
  Note: This dataset is missing significant data, and tends to only contain tennis courts in urban counties.

- **County Population Data**: `counties.csv`  
  Contains county-level population estimates for multiple years.  

- **U.S. Counties Shapefile**: `UScounties.shp`  
  Used for mapping counties in geospatial visualizations.

## Methods

1. **Data Cleaning and Preparation**  
   - Selected relevant columns from tennis court and county datasets  
   - Retained the most recent population estimates for each county  
   - Converted court latitude/longitude into GeoDataFrame geometry  

2. **Geospatial Analysis**  
   - Assigned tennis courts to counties using a spatial join  
   - Counted total courts per county and calculated courts per 10,000 residents  
   - Excluded Alaska and Hawaii for contiguous U.S. visualizations  

3. **Underserved Counties Identification**  
   - Defined underserved counties as those in the bottom 25% of court density but top 25% of population  
   - Filtered out counties with zero courts for clarity in analysis and maps  

4. **Visualization**  
   - Plotted maps of:
     - **Tennis courts per 10,000 people**
     - **Number of courts**
   - Highlighted counties with courts while showing the full continental U.S. outline in light gray  
   - Removed counties with zero courts to focus on actual court availability

## Key Findings

- Many counties have few or no tennis courts relative to population  
- The top underserved counties (by population and low court density) are highlighted for potential investment  
- Visualizations clearly show geographic disparities in tennis court availability

## Technologies & Libraries

- Python 3  
- pandas, geopandas, shapely  
- matplotlib, seaborn  

## Usage

1. Clone the repository:  
   ```bash
   git clone <repository_url>
   cd <repository_folder>