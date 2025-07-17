        
import requests
from datetime import date, datetime, timedelta

class SyriaEarthquakeFetcher:
    BASE_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"
    NEWS_URL = 'https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_day.geojson'
    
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
    
    def timestamp_to_date( timestamp_ms):
        
        timestamp_seconds = timestamp_ms / 1000  
        date = datetime.utcfromtimestamp(timestamp_seconds)  

        formatted_date = date.strftime("%B %d, %Y, %H:%M:%S")
        return formatted_date
    
    def is_in_syria(self, quacks):
        syria_quacks = []
        
        # Check if "Syria" is mentioned in the place description
        for eq in quacks : 
            title = eq['properties'].get('title', '')
            if 'syria' in title.lower() or 'سوريا' in title.lower():
                syria_quacks.append(title)
        
        return syria_quacks

    def fetch(self):
        try:
            response = requests.get(self.BASE_URL, params=self.get_params())
            response.raise_for_status()
            all_quakes = response.json().get("features", [])
            
            # Filter for Syria-specific earthquakes
            syria_quakes =  self.is_in_syria(all_quakes)
            print(syria_quakes)
            return syria_quakes
        except requests.RequestException as e:
            print(f"Error fetching earthquakes: {e}")
            return []
    
    @classmethod
    def get_news(cls) :
        try: 
            response = requests.get(cls.NEWS_URL)
            response.raise_for_status()
            news = response.json().get("features", [])
            news = [{
                "mag" : eq.get("properties").get("mag"),
                "place": eq.get("properties").get("place"),
                "title" : eq.get("properties").get("title"),
                "time" : cls.timestamp_to_date(eq.get("properties").get("time"))
                } for eq in news]
            
            return news
        except requests.RequestException as e:
            print(f"Error fetching earthquakes: {e}")

# # Example usage
fetcher = SyriaEarthquakeFetcher(days_back=30, min_magnitude=4)
earthquakes = SyriaEarthquakeFetcher.get_news()
print(earthquakes)

# if earthquakes:
#     print(f"Found {len(earthquakes)} earthquake(s) in Syria:")
#     for eq in earthquakes:
#         print(f"{eq['properties']['place']} - Magnitude: {eq['properties']['mag']}")
# else:
#     print("No recent earthquakes detected in Syria.")