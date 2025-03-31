import requests
import polyline
from django.conf import settings

class GraphHopperHelper:
    _APIKEY = settings.GRAPH_HOPPER_API_KEY
    _BASE_URL = "https://graphhopper.com/api/1"
    
    @classmethod
    def get_route(cls, start, end):
        url = f"{cls._BASE_URL}/route"
        params = {
        "key": cls._APIKEY,
        "point": [f"{start[1]},{start[0]}", f"{end[0]},{end[1]}"],
        "profile": "car", 
        "locale": "ar",
        "calc_points": True,
        "instructions": True}
        response = requests.get(url,params)
        data = response.json()
        return polyline.decode(data["paths"][0]["points"])
