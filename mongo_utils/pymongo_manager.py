from pymongo import ReturnDocument
from mongo_utils.pymongo_connection import MongoDBConnection


class PyMongoManager:
    
    def __init__(self, name, *args, **kwargs):
        self.collection = MongoDBConnection.get_collection(name)
        
    def create_indexs(self,indexes):
        self.collection.create_index(indexes)
    
    def create(self, data):
        return self.collection.insert_one(data)
    
    def update(self, filter, data, upsert=False):
        return self.collection.find_one_and_update(filter, data, upsert=upsert,return_document=ReturnDocument.AFTER)
    
    def delete(self, filter):
        return self.collection.delete_one(filter)
    
    def find(self, query):
        return self.collection.find(query)