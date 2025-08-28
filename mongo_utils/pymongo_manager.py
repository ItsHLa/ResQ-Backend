from django.conf import settings
from pymongo import ReturnDocument
from mongo_utils.pymongo_connection import MongoDBConnection

class PyMongoManager:

    def __init__(self, 
                collection_name,
                *args, **kwargs):
        self.collection = MongoDBConnection.get_collection(collection_name)
        

    def create_indexes(self, indexes):
        self.collection.create_index(indexes)

    def create(self, data):
        return self.collection.insert_one(data)

    def update(self, filter,  updated_data, upsert=True):
        return self.collection.find_one_and_update(
            filter,
            updated_data,
            
            upsert=upsert,
            return_document=ReturnDocument.AFTER
        ) 
         
    def update_all(self, filter,  updated_data):
        return self.collection.update_many(
            filter,
            updated_data,
        ) 
    def delete(self, filter):
        return self.collection.delete_one(filter)

    def find(self, query , projection = None):
        result = self.collection.find(query , projection)
        return result

    def find_one(self, query, projection = None):
        result=  self.collection.find_one(query,projection)
        return result

    def aggregate(self, pip):
        result= self.collection.aggregate(pip)
        return result
    