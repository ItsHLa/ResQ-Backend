import asyncio
from django.conf import settings
import aiohttp
import logging

import polyline
logging.basicConfig(level=logging.DEBUG)

class RouteFinder:
    _APIKEY = settings.GRAPH_HOPPER_API_KEY
    def __init__(self, start, data):
        self.start = start
        nearst = [point["coordinates"] for point in data]
        logging.debug(f"{nearst}")
        self.goals = nearst

    async def get_route(self, session, goal):
        
        url = f"https://graphhopper.com/api/1/route?point={self.start[1]},{self.start[0]}&point={goal[1]},{goal[0]}&key={self._APIKEY}"
        async with session.get(url) as response:
            data = await response.json()
            return {"path": polyline.decode(data["paths"][0]["points"])}

    async def find_path_async(self):
        paths = []
        async with aiohttp.ClientSession() as session:
            tasks = [self.get_route(session, goal) for goal in self.goals]
            paths = await asyncio.gather(*tasks)
        return paths


