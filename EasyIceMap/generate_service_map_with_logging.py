
import pandas as pd
import folium
from folium.plugins import MarkerCluster, HeatMap
from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter

# Load Excel
df = pd.read_excel("Grouped_Cleaned_Dispatch_Report.xlsx")

# Setup geocoder with timeout and retries
geolocator = Nominatim(user_agent="easyice_map_generator", timeout=10)
geocode = RateLimiter(
    geolocator.geocode,
    min_delay_seconds=1,
    max_retries=3,
    error_wait_seconds=5,
    swallow_exceptions=True
)

# Geocode with progress printout
df['Lat'] = None
df['Lon'] = None
total = len(df)
for i, row in df.iterrows():
    print(f"📍 Geocoding {i+1} of {total}: {row['Full Address']}")
    try:
        location = geocode(row['Full Address'])
        if location:
            df.at[i, 'Lat'] = location.latitude
            df.at[i, 'Lon'] = location.longitude
    except Exception as e:
        print(f"⚠️ Error geocoding {row['Full Address']}: {e}")

# Drop rows without coordinates
df.dropna(subset=['Lat', 'Lon'], inplace=True)

# Create map
center = [df['Lat'].mean(), df['Lon'].mean()]
service_map = folium.Map(location=center, zoom_start=6)
marker_cluster = MarkerCluster().add_to(service_map)

# Add markers
for _, row in df.iterrows():
    popup = f"<b>Account:</b> {row['Account Name']}<br><b>Address:</b> {row['Full Address']}<br><b>Calls:</b> {row['Service Call Count']}"
    folium.Marker(location=[row['Lat'], row['Lon']], popup=popup).add_to(marker_cluster)

# Add heatmap
heat_data = [[row['Lat'], row['Lon'], row['Service Call Count']] for _, row in df.iterrows()]
HeatMap(heat_data, radius=15).add_to(service_map)

# Save map
service_map.save("Service_Call_Map.html")
print("✅ Map created successfully: Service_Call_Map.html")
