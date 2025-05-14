
# #     'starttime': "2023-01-01",  
# # 'endtime': "2023-12-31"
# import requests
# from datetime import date, timedelta

# class SyriaEarthquakeFetcher:
#     BASE_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"
    
#     BOUNDS = {
#         "minlatitude": 32.0,
#         "maxlatitude": 37.5,
#         "minlongitude": 35.5,
#         "maxlongitude": 42.0,
#     }

#     def __init__(self, days_back=7, min_magnitude=None):
#         self.start_date = date.today() - timedelta(days=days_back)
#         self.end_date = date.today()
#         self.min_magnitude = min_magnitude

#     def get_params(self):
#         params = {
#             "format": "geojson",
#             'starttime': "2023-01-01",
#             'endtime': "2023-12-31",
#             # "starttime": self.start_date.isoformat(),
#             # "endtime": self.end_date.isoformat(),
#             **self.BOUNDS,
#         }
#         if self.min_magnitude:
#             params["minmagnitude"] = self.min_magnitude
#         return params

#     def fetch(self):
#         try:
#             response = requests.get(self.BASE_URL, params=self.get_params())
#             response.raise_for_status()
#             return response.json().get("features", [])
#         except requests.RequestException as e:
#             print(f"Error fetching earthquakes: {e}")
#             return []


# fetcher = SyriaEarthquakeFetcher(days_back=3, min_magnitude=4)
# earthquakes = fetcher.fetch()
# for eq in earthquakes:
#         print(f"{eq['properties']['place']} - Magnitude: {eq['properties']['mag']}")
        
import requests
from datetime import date, timedelta

class SyriaEarthquakeFetcher:
    BASE_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"
    
    # Slightly wider bounding box to capture border regions
    BOUNDS = {
        "minlatitude": 32.0,
        "maxlatitude": 37.5,
        "minlongitude": 35.5,
        "maxlongitude": 42.0,
    }

    def __init__(self, days_back=7, min_magnitude=None):
        self.start_date = date.today() - timedelta(days=days_back)
        self.end_date = date.today()
        self.min_magnitude = min_magnitude

    def get_params(self):
        params = {
            "format": "geojson",
            # "starttime": self.start_date.isoformat(),
            # "endtime": self.end_date.isoformat(),
             'starttime': "2023-01-01",
            'endtime': "2023-12-31",
            **self.BOUNDS,
        }
        if self.min_magnitude:
            params["minmagnitude"] = self.min_magnitude
        return params

    def is_in_syria(self, eq):
        # Check if "Syria" is mentioned in the place description
        place = eq['properties'].get('place', '').lower()
        if 'syria' in place or 'سوريا' in place:
            return True
        
        # Additional check by coordinates if needed
        # You could add more precise geographic checks here
        return False

    def fetch(self):
        try:
            response = requests.get(self.BASE_URL, params=self.get_params())
            response.raise_for_status()
            all_quakes = response.json().get("features", [])
            
            # Filter for Syria-specific earthquakes
            syria_quakes = [eq for eq in all_quakes if self.is_in_syria(eq)]
            
            return syria_quakes
        except requests.RequestException as e:
            print(f"Error fetching earthquakes: {e}")
            return []


# # Example usage
# fetcher = SyriaEarthquakeFetcher(days_back=30, min_magnitude=4)
# earthquakes = fetcher.fetch()

# if earthquakes:
#     print(f"Found {len(earthquakes)} earthquake(s) in Syria:")
#     for eq in earthquakes:
#         print(f"{eq['properties']['place']} - Magnitude: {eq['properties']['mag']}")
# else:
#     print("No recent earthquakes detected in Syria.")