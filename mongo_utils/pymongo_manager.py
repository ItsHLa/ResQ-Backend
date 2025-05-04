from django.conf import settings
from pymongo import ReturnDocument
from mongo_utils.pymongo_connection import MongoDBConnection
from utils.encryption_helper import EncryptorHelper

class PyMongoManager:

    def __init__(self, 
                collection_name,
                enable_encryption = settings.ENCRYPTON,
                *args, **kwargs):
        self.encryption = enable_encryption
        self.collection = MongoDBConnection.get_collection(collection_name)
        if self.encryption:
            self.encryptor = EncryptorHelper()

    def create_indexes(self, indexes):
        self.collection.create_index(indexes)

    def create(self, data):
        if self.encryption:
            data = self.encryptor.encrypt_data(data)
        return self.collection.insert_one(data)

    def update(self, filter,  updated_data, upsert=False):
        if self.encryption:
                filter = self.encryptor.encrypt_data(filter)
                updated_data= self.encryptor.encrypt_data(updated_data)
        return self.collection.find_one_and_update(
            filter,
            updated_data,
            upsert=upsert,
            return_document=ReturnDocument.AFTER
        )
    
    # def add_array_field(self, search_field, search_value, array_field, updated_data, upsert=False):
    #     search_value = self.encrypt_helper.encrypt_data(search_value)
    #     updated_data= self.encrypt_helper.encrypt_data(updated_data)
    #     return self.collection.find_one_and_update(
    #         {search_field : search_value},
    #         {"$push": { array_field : updated_data }},
    #         upsert=upsert,
    #         return_document=ReturnDocument.AFTER
    #     )
        
    # def remove_array_field(self, search_field, search_value, array_field, updated_data, upsert=False):
    #     search_value = self.encrypt_helper.encrypt_data(search_value)
    #     updated_data= self.encrypt_helper.encrypt_data(updated_data)
    #     return self.collection.find_one_and_update(
    #         {search_field : search_value},
    #         {"$remove": { array_field : updated_data }},
    #         upsert=upsert,
    #         return_document=ReturnDocument.AFTER
    #     )

    def delete(self, filter):
        if self.encryption:
            filter = self.encryptor.encrypt_data(filter)
        return self.collection.delete_one(filter)

    def find(self, query):
        if self.encryption:
            query = self.encryptor.encrypt_data(query)
        result = self.collection.find(query)
        if self.encryption:
            result = self.encryptor.decrypt_data(result)
        return result

    def find_one(self, query):
        if self.encryption:
            query = self.encryptor.encrypt_data(query)
        result=  self.collection.find_one(query)
        if self.encryption:
            result = self.encryptor.decrypt_data(result)
        return result

    def aggregate(self, pip):
        result= self.collection.aggregate(pip)
        return result
        # if self.encryption:
        #     result = self.encryptor.decrypt_data(result)
        # return result
    