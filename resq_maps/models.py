from pymongo import GEOSPHERE
from mongo_utils.pymongo_manager import PyMongoManager
from utils.open_street_api import NominatimReverse

class PlacesManager(PyMongoManager):
    
    def find_in_db(self, lat, lon):
        place = list(resqPlaces.get_nearby_places(coordinates={"lat" : lat,"lon" : lon}, max_distance=25))
        print(place)
        if  not place == []:
            place = place[0]
        else: 
            place = None
        return place
        
    
    def get_from_api(self, lat, lon):
        response = NominatimReverse.get_response(lat, lon)
        print(response)
        response["coordinates"] = [float(response["lat"]),float(response["lon"])]
        result = resqPlaces.create(response)
        place = resqPlaces.find_one({"_id" : result.inserted_id})
        return place
    
    def get_places_types(self):
        return resqPlaces.collection.distinct("type")
    
    def get_nearby_places(self, coordinates, place_type=None, max_distance=1000):
        
        pipeline = [{
            "$geoNear": {
                "near": {
                    "type": "Point",
                    "coordinates": [coordinates["lat"],coordinates["lon"]],
                },
                "maxDistance": max_distance,
                "distanceField": "distance",   
                "spherical": True, 
                "key" : "coordinates" 
                 
            }
        },
        {"$match":{"type": place_type} if place_type else {},},
        {"$sort": {"distance": 1} },
        {"$limit" : 4},
        {"$project": {"_id": 1, "lat": 1, "lon":1,"coordinates":1, "display_name":1, "distance": 1}}]
        
        return self.aggregate(pipeline)
    
    
resqPlaces = PlacesManager(collection_name="resq_places")
resqPlaces.create_indexes([("coordinates", "2dsphere")]) #CHANGE HERE "location.coordinates"