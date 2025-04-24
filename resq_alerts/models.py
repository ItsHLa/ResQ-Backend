from datetime import datetime
from bson import ObjectId
from django.db import models
from pymongo import GEOSPHERE, ReturnDocument
from mongo_utils.pymongo_connection import MongoDBConnection
# Create your models here.

class AlertManager:
    _collection = MongoDBConnection.get_collection("resq_alerts")
    _collection.create_index([("coordinates", GEOSPHERE)])
    _collection.create_index([("team_status", -1),("total_damaged_users", -1), ("avg_danger", -1)])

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
    
    _DANGER_LEVEL ={
    "safe": 0,
    "other": 1,
    "injured": 2,
    "medical_emergency": 3,
    "missing_person": 3,
    "collapsed_building": 4,
    "trapped": 5,
    "fire_aftershock": 5,
    "need_rescue": 5 }
    
    @classmethod
    def get_danger_level(cls, danger):
        return cls._DANGER_LEVEL[danger]
    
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
        danger_level = cls.get_danger_level(data["emergency_type"])
        query = {'coordinates': [
            float(data['lon']),
            float(data['lat']),
            ]}
        
        update = {
                "$inc" : {
                    "count" : 1,
                    "danger_total": danger_level,
                    'total_damaged_users' : 1
                },
                "$addToSet" :{
                    "damaged_users" :data["user_id"] ,
                    "emergency_type" : data["emergency_type"]
                    },
                "$set" :{
                    "last_updated" : datetime.now()
                },
                "$setOnInsert" : {
                    "lat" : data["lat"],
                    "lon" : data["lon"],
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
            "avg_danger": { '$cond' : [
                {'$gt' :["$count", 0]},
                {'$divide' : [
                    { '$toDouble': "$danger_total" },
                    { '$toDouble': "$count" }]},0] },
            "last_updated": 1,
            "team_status": 1,
            "location" : 1,
            "coordinates" : 1,
            "count" : 1,
            "damaged_users" :1,
        }
    },
            {"$sort":{
                "team_status" : -1,
                "avg_danger":-1,
                "count" : -1,
                "last_updated": -1,
                "total_damaged_users" : -1
                }},
            {"$project":{
        "_id": 1,
        "coordinates" : 1,
        "location" : 1, 
        "avg_danger" : 1,
        "team_status": 1,
        "count" :1,
        "damaged_users" :1,
        "total_damaged_users" : 1
        }}]
        return cls._collection.aggregate(pip)
    
    @classmethod
    def get_data(cls, user): 
        pip = [
    {
        "$geoNear": {
            "near": user,  
            "distanceField": "distance",
            "spherical": True
        }
    },  
    {"$project": {"_id": 0, "coordinates": 1, "distance": 1}},
    {"$limit" : 5}]
        return cls._collection.aggregate(pip);  
        