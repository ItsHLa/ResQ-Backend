
#     'starttime': "2023-01-01",  
# 'endtime': "2023-12-31"
import requests
from datetime import date, timedelta

class SyriaEarthquakeFetcher:
    BASE_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"
    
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
            'starttime': "2023-01-01",
            'endtime': "2023-12-31",
            # "starttime": self.start_date.isoformat(),
            # "endtime": self.end_date.isoformat(),
            **self.BOUNDS,
        }
        if self.min_magnitude:
            params["minmagnitude"] = self.min_magnitude
        return params

    def fetch(self):
        try:
            response = requests.get(self.BASE_URL, params=self.get_params())
            response.raise_for_status()
            return response.json().get("features", [])
        except requests.RequestException as e:
            print(f"Error fetching earthquakes: {e}")
            return []


