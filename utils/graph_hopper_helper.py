import polyline
import requests
from django.conf import settings

class GraphHopperHelper:
    _APIKEY = settings.GRAPH_HOPPER_API_KEY
    
    @staticmethod
    def closest_route(start,goal):
       url =  f"https://graphhopper.com/api/1/route?point={start[1]},{start[0]}&point={goal[1]},{goal[0]}&key={GraphHopperHelper._APIKEY}"
       try:
                response = requests.get(url)
                data = response.json()
                paths = data.get("paths")
                if paths:
                    print(paths)
                    return {"path": polyline.decode(paths[0]["points"])}
                return {"path": "Could not find path"}
       except Exception as e:
                print(f"[GraphHopper Error] {str(e)}")
                return {"path": "Could not find path"}

    @staticmethod
    def reverse_geocode_graphhopper(lat, lon):
        url = "https://graphhopper.com/api/1/geocode"
        params = {
            "point": f"{lat},{lon}",
            "reverse": "true",
            "locale": "en",
            "key": GraphHopperHelper._APIKEY
        }

        try:
            response = requests.get(url, params=params, timeout=10)
            data = response.json()

            hit = data.get("hits")
            if hit:
                address = hit[0].get("name", "Unknown")
                street = hit[0].get('street', 'No street info')
                city = hit[0].get('city', 'No city info')
                info = {
                        "address": address,
                        "street": street,
                        "city": city
                    }
                
                return info

            return {"location": "Unknown location"}

        except Exception as e:
            print(f"[GraphHopper Error] {str(e)}")
            return {"location": "Unknown location"}
