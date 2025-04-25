from datetime import datetime

from pymongo import GEOSPHERE
from mongo_utils.pymongo_manager import PyMongoManager
# Create your models here.


class AlertManager:
    
    def __init__(self, *args, **kwargs):
        self.resq_alerts = PyMongoManager(name= "resq_alerts")
        self.resq_alerts.create_indexs([("coordinates", GEOSPHERE), ("team_status", -1), ("total_damaged_users", -1), ("avg_danger", -1)  ])
    

    _TEAM_STATUS = {
        "Area Handled" :0,
        "On Site" : 1,
        "Assistance Required":2,
        "No Team on Site" :3
    }
    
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


    def create_or_update(self, data):
        danger_level = self._DANGER_LEVEL[data["emergency_type"]]
        query = {
            'coordinates': [float(data['lon']),float(data['lat'])]
            }
        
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
                    "team_status" : self._TEAM_STATUS["No Team on Site"],
                    "location" : data["location"],
                    "created at" : datetime.now()
                }
            }
        return self.resq_alerts.update(
            filter=query,
            data=update,
            upsert=True
        )
        
    def update_team_status(self, alert, data):
        data["team_status"] = TeamStatusManager.get_team_status(data["team_status"])
        return self.resq_alerts.update(
           filter= {"_id":alert},
           data= {"$set" :data})
        
    def get_all_locations(self):
        pip = [{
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
        return self.resq_alerts.collection.aggregate(pip)
    
    
    def get_data(self, user): 
        pip = [{
        "$geoNear": {
            "near": user,  
            "distanceField": "distance",
            "spherical": True
        }
    },  
    {"$project": {"_id": 0, "coordinates": 1, "distance": 1}},
    {"$limit" : 5}]
        return self.resq_alerts.collection.aggregate(pip);  


class TeamStatusManager : 
    _TEAM_STATUS = [
        "Area Handled" ,
        "On Site",
        "Assistance Required",
        "No Team on Site" 
    ]
    
    @classmethod
    def set_team_status(cls, status):
        return cls._TEAM_STATUS.index(status)
    
    @classmethod
    def get_team_status(cls, status):
        return cls._TEAM_STATUS[status]