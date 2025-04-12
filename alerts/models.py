from datetime import datetime
from django.db import models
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
        "Done",
        "Arrived",
        "None",
        "Need Support"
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
        query = {'lat': data['lat'],
                'lon': data['lon'],
                'severity' :cls.set_severity(data["severity"])}
        update = {
                "$inc" : {
                    "count" : 1
                },
                "$addToSet" :{
                    "damaged_users" :data["user_id"] 
                    },
                "$set" :{
                    "last_updated" : datetime.now()
                },
                "$setOnInsert" : {
                    "team_status" : cls.set_team_status("None"),
                    # "damaged_users" : [data["user_id"]],
                    "created at" : datetime.now()
                }
            }
        return cls._collection.update_one(
            query,update,upsert=True
        )
        
    @classmethod
    def update_team_status(cls, alert, data):
        return cls._collection.update_one(
            {"_id":alert},
            {"$set" : data})
    