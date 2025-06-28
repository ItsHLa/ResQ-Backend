# import asyncio
# from django.conf import settings
# import aiohttp
# import logging
# from .models import resqPlaces
# import polyline

# logging.basicConfig(level=logging.DEBUG)

# class SuggestPlaces:
#     _APIKEY = settings.GRAPH_HOPPER_API_KEY
#     def __init__(self, start, end):
#         self.start = start
#         self.end = end
        
#     async def get_route(self, session, goal):
        
#         url = f"https://graphhopper.com/api/1/route?point={self.start["lat"]},{self.start["lon"]}&point={goal["lat"]},{goal["lon"]}&key={self._APIKEY}"
#         async with session.get(url) as response:
#             data = await response.json()
#             # logging.debug(f"{data}")
#             if 'paths' in data.keys():
#                 return {"path": [
#                     {
#                         "lat" : point[0],
#                         "lon" : point[1]
#                     } for point in polyline.decode(data["paths"][0]["points"])
#                 ]}
            

#     async def find_path_async(self):
#         paths = []
#         async with aiohttp.ClientSession() as session:
#             tasks = [self.get_route(session, near) for near in self.end]
#             paths = await asyncio.gather(*tasks)
#         return paths

import asyncio
import logging
import aiohttp
import polyline

logging.basicConfig(level=logging.DEBUG)

class SuggestPlaces:
    def __init__(self, start, end):
        self.start = start
        self.end = end
        self.osrm_server = "http://router.project-osrm.org"
        
    async def get_route(self, session, goal):
        # OSRM API format: /route/v1/{profile}/{coordinates}
        url = f"{self.osrm_server}/route/v1/driving/{self.start['lon']},{self.start['lat']};{goal['lon']},{goal['lat']}?overview=full"
        
        async with session.get(url) as response:
            data = await response.json()
            logging.debug(f"OSRM response: {data}")
            
            if response.status == 200 and 'routes' in data:
                # Decode the polyline from OSRM response
                points = polyline.decode(data['routes'][0]['geometry'])
                return {
                    "path": [
                        {
                            "lat": point[0],
                            "lon": point[1]
                        } for point in points
                    ],
                    "distance": data['routes'][0]['distance'],  # in meters
                    "duration": data['routes'][0]['duration']    # in seconds
                }
            return None

    async def find_path_async(self):
        async with aiohttp.ClientSession() as session:
            tasks = [self.get_route(session, near) for near in self.end]
            paths = await asyncio.gather(*tasks)
        return [path for path in paths if path is not None]  # Filter out None responses
