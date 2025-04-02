from mongo_utils.pymongo_connection import MongoDBConnection
from pymongo import GEOSPHERE



class PlacesManager:
    _collection = MongoDBConnection.get_collection("places")
    _collection.create_index([("coordinates", GEOSPHERE)])
   
    @classmethod
    def get_data(cls, user, category): 
        pip = [
    {
        "$geoNear": {
            "near": user,  
            "distanceField": "distance",
            "spherical": True
        }
    },
    {"$match": {"category": category}},  
    {"$project": {"_id": 0, "coordinates": 1, "distance": 1}},
    {"$limit" : 5}]
        return cls._collection.aggregate(pip);  
        