        
import math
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

    

    @classmethod
    def get_params(self):
        params = {
            "format": "geojson",
             'starttime': "2023-01-01",
            'endtime': "2023-12-31",
            **self.BOUNDS,
        }
       
        return params
   
    def timestamp_to_date( timestamp_ms):
        
        timestamp_seconds = timestamp_ms / 1000  
        date = datetime.utcfromtimestamp(timestamp_seconds)  

        formatted_date = date.strftime("%B %d, %Y, %H:%M:%S")
        return formatted_date
    
    @classmethod
    def is_in_syria(cls, quacks):
        syria_quacks = []
        
        # Check if "Syria" is mentioned in the place description
        for eq in quacks : 
            title = eq['properties'].get('title', '')
            if 'syria' in title.lower() or 'سوريا' in title.lower():
                syria_quacks.append(eq)
        
        return syria_quacks

    @classmethod
    def fetch(cls, filter_syria = None):
        try:
            response = requests.get(cls.BASE_URL, params=cls.get_params())
            response.raise_for_status()
            all_quakes = response.json().get("features", [])
            
             
            
            # Filter for Syria-specific earthquakes
            syria_quakes =  SyriaEarthquakeFetcher.is_in_syria(all_quakes)
            syria_quakes = [{
                "lat" : eq.get("geometry").get("coordinates")[1],
                "lon" : eq.get("geometry").get("coordinates")[0],
                "depth" : eq.get("geometry").get("coordinates")[2],
                "mag" : eq.get("properties").get("mag"),
                "place": eq.get("properties").get("place"),
                "title" : eq.get("properties").get("title"),
                "time" : cls.timestamp_to_date(eq.get("properties").get("time"))
                } for eq in syria_quakes]
            print(syria_quakes)
            return syria_quakes
        except requests.RequestException as e:
            print(f"Error fetching earthquakes: {e}")
            return []
    
    @classmethod
    def get_news(cls, filter_syria=None) :
        try: 
            response = requests.get(cls.NEWS_URL)
            response.raise_for_status()
            news = response.json().get("features", [])
            if(filter_syria) :
                news =  cls.is_in_syria(quacks=news)
            news = [{
                "lat" : eq.get("geometry").get("coordinates")[1],
                "lon" : eq.get("geometry").get("coordinates")[0],
                "depth" : eq.get("geometry").get("coordinates")[2],
                "mag" : eq.get("properties").get("mag"),
                "place": eq.get("properties").get("place"),
                "title" : eq.get("properties").get("title"),
                "time" : cls.timestamp_to_date(eq.get("properties").get("time"))
                } for eq in news]
            
            return news
        except requests.RequestException as e:
            print(f"Error fetching earthquakes: {e}")

