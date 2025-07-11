from pymongo import GEOSPHERE
from mongo_utils.pymongo_manager import PyMongoManager

class PlacesManager(PyMongoManager):
    
    def get_places_types(self):
        return resqPlaces.collection.distinct("type")
    
    def get_nearby_places(self, coordinates, place_type=None, max_distance=1000):
        
        pipeline = [{
            "$geoNear": {
                "near": {
                    "type": "Point",
                    "coordinates": [coordinates["lat"],coordinates["lon"]]
                },
                "distanceField": "distance",   
                "spherical": True, 
                "key" : "coordinates" # CHANGE HERE "location.coordinates"
                 
            }
        },
        {"$match":{"type": place_type} if place_type else {},},
        {"$sort": {"distance": 1} },
        {"$limit" : 4},
        {"$project": {"_id": 1, "lat": 1, "lon":1, "display_name":1, "distance": 1}}]
        
        return self.aggregate(pipeline)
    
    
resqPlaces = PlacesManager(collection_name="resq_places")
resqPlaces.create_indexes([("coordinates", "2dsphere")]) #CHANGE HERE "location.coordinates"