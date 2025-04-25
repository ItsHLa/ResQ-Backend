from datetime import datetime
import requests

class USGSHelper:
    _BASE_URL = 'https://earthquake.usgs.gov/fdsnws/event/1/query'
    _LATITUDE = '34.8021'
    _LONGITUDE = '38.9968'
    
    @classmethod
    def check_earthquakes(cls):
        params = {
        'format': 'geojson',
        'latitude': cls._LATITUDE,
        'longitude': cls._LONGITUDE,
        'maxradiuskm': "1000", 
        'minmagnitude': "4.0" 
    }
        response = requests.get(cls._BASE_URL, params=params)
        data = response.json()
        return data["place"]
    
LATITUDE = '34.8021'
LONGITUDE = '38.9968'



base_url = 'https://earthquake.usgs.gov/fdsnws/event/1/query'
params = {
        'format': 'geojson',
        'latitude': LATITUDE,
        'longitude': LONGITUDE,
        'maxradiuskm': "1000",  # Adjust the radius as needed
        'minmagnitude': "4.0" , # Adjust the magnitude threshold as needed
        'starttime': "2023-01-01",  # Try a broader time range
    'endtime': "2023-12-31"
    }


response = requests.get(base_url, params=params)
# print(response.status_code)
# print(f"{response.text}")
data = response.json()
print(USGSHelper.check_earthquakes())