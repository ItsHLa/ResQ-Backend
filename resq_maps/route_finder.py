import asyncio
from django.conf import settings
import aiohttp
import logging
from .models import resqPlaces
import polyline

logging.basicConfig(level=logging.DEBUG)

class SuggestPlaces:
    _APIKEY = settings.GRAPH_HOPPER_API_KEY
    def __init__(self, start, end):
        self.start = start
        self.end = end
        
        
    

    async def get_route(self, session, goal):
        
        url = f"https://graphhopper.com/api/1/route?point={self.start["lat"]},{self.start["lon"]}&point={goal["lat"]},{goal["lon"]}&key={self._APIKEY}"
        async with session.get(url) as response:
            data = await response.json()
            # logging.debug(f"{data}")
            if 'paths' in data.keys():
                return {"path": [
                    {
                        "lat" : point[0],
                        "lon" : point[1]
                    } for point in polyline.decode(data["paths"][0]["points"])
                ]}
            

    async def find_path_async(self):
        paths = []
        async with aiohttp.ClientSession() as session:
            tasks = [self.get_route(session, near) for near in self.end]
            paths = await asyncio.gather(*tasks)
        return paths


