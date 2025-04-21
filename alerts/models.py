from datetime import datetime
from bson import ObjectId
from django.db import models
from pymongo import ReturnDocument
from mongo_utils.pymongo_connection import MongoDBConnection
# Create your models here.

class AlertManager:
    _collection = MongoDBConnection.get_collection("alerts")
    _SEVERITY = [
        "None",
        "Low" ,
        "Medium" ,
        "High"  
    ]
    _TEAM_STATUS = [
        "Area Handled",
        "On Site",
        "Assistance Required",
        "No Team on Site"
    ]
    
    @classmethod
    def set_severity(cls, severity):
        return cls._SEVERITY.index(severity)
    
    @classmethod
    def set_team_status(cls, status):
        return cls._TEAM_STATUS.index(status)
    
    @classmethod
    def get_severity(cls, severity):
        return cls._SEVERITY[severity]
    
    @classmethod
    def get_team_status(cls, status):
        return cls._TEAM_STATUS[status]
    
    @classmethod
    def create_or_update(cls, data):
        print(data)
        severity = cls.set_severity(data["severity"])
        query = {'lat': data['lat'],
                'lon': data['lon']}
        
        update = {
                "$inc" : {
                    "count" : 1
                },
                "$addToSet" :{
                    "damaged_users" :data["user_id"] ,
                    'severity' :severity,
                    },
                "$set" :{
                    "last_updated" : datetime.now()
                },
                "$setOnInsert" : {
                    "team_status" : cls.set_team_status("No Team on Site"),
                    "location" : data["location"],
                    "created at" : datetime.now()
                }
            }
        return cls._collection.find_one_and_update(
            query,update,upsert=True,return_document=ReturnDocument.AFTER
        )
        
    @classmethod
    def update_team_status(cls, alert, data):
        data["team_status"] = cls.set_team_status(data["team_status"])
        return cls._collection.update_one(
            {"_id":alert},
            {"$set" :data})
        
    @classmethod
    def get_all_locations(cls):
        pip = [
        {
        "$project": {
            "_id" : 1,
            "avg_danger": { "$avg": "$severity" },
            "last_updated": 1,
            "team_status": 1,
            "location" : 1,
            "lat" : 1,
            "lon" : 1,
            "count" : 1,
            "damaged_users" :1,
            "city" : 1,
            "street" : 1
        }
    },
            {"$sort":{
                
                "team_status" : -1,
                "avg_danger":-1,
                "count" : -1,
                "last_updated": -1,
                
                }},
            {"$project":{
        "_id": 1,  
        "lat": 1,
        "lon": 1,
        "location" : 1, 
        "avg_danger" : 1,
        "team_status": 1,
        "count" :1,
        "damaged_users" :1,
        "city" : 1,
        "street" : 1
        }
            }
            ]
        return cls._collection.aggregate(pip)