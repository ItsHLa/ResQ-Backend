from mongo_utils.pymongo_connection import MongoDBConnection
# Create your models here.


class PlacesManager:
    _collection = MongoDBConnection.get_collection("places")
   
    @classmethod
    def get_data(cls,category): 
        pip =[ 
            {"$match" : {"category" : category}},
            {"$project" : {
                "_id" : 0,
                "coordinates" : 1
            }
        }]
        return list(cls._collection.aggregate(pip))
        