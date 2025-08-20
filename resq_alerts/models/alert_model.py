from datetime import datetime
from enum import Enum
import numpy as np
from profiles.models import profiles
from bson import ObjectId
from mongo_utils.pymongo_manager import PyMongoManager
from .resq_report_model  import resqReports
from .emergency_type_models  import resqEmergency
from profiles.models import profiles
import math 



class TeamStatus(Enum):
    TEAM_HANDLED_SITE = 0
    TEAM_ON_SITE = -2.0
    TEAM_NEED_BACKUP = 1
    NO_TEAM_ON_SITE = 0.5
    def __init__(self, code):
        self.code = code
        
    @property
    def formate_name(self):
        return self.name.replace("_", " ").title() 

class AlertManager(PyMongoManager):
    

    def calculate_rank(self, id, team_status):
    # 1. Get avg_danger between [0-10]
        avg_danger = max(0, min(resqReports.get_avg(id=id).get("avg_danger", 0),10))
        
    # 2. Calculate damaged_users
        unknown_users = len(profiles.find({"last_location": id, "status": "Unknown"}).distinct("user_id"))
        unsafe_users = len(profiles.find({"last_location": id, "status": "UnSafe"}).distinct("user_id"))
        damaged_users = unknown_users + unsafe_users
        
    # 3. Normalize damaged_users to damaged_weight
        damaged_weight = math.log10(1 + damaged_users)
        
    # 4. Calculate Rank
        rank = max(0, min(
        avg_danger * 0.4 +       # weight 40%  for avg_danger
        damaged_weight * 0.5 +   # weight 50%  for damaged_weight
        team_status * 0.1,       # weight 10% for team_status
        10
    ))
    
        return round(rank, 2), str(damaged_users)  
     
    def categorize_situation(self, rank): 
        
        if ( 8 < rank <= 10 ):
            return "Critical"  
        if ( 6 < rank <= 8 ):
            return "High"
        if ( 3 < rank <= 6 ):
            return "Moderate"
        if ( rank <= 3 ):
            return "Low"
                   
    def get_damaged_users(self, id):
        pipeline = [
        {"$match": {
            "last_location" : id,
            "status": {"$in": ["Unknown", "UnSafe"]}}},
        {"$project": {
            "_id" : 1,
            "photo_url" : 1,
            "status": 1,
           "user_id" : 1}
        }]
        return profiles.aggregate(pipeline)
        
    def create_alert(self, data): 
        print(datetime.now())
        rank , damaged_users = self.calculate_rank(id=data["location"]["_id"],
                                                   team_status=TeamStatus.NO_TEAM_ON_SITE.code)
        categorize = self.categorize_situation(rank) 
        print(categorize)
        update = {
                "$inc" : {
                    "total_count" : 1,
                     },
                "$addToSet" :{
                    "tags" :{ "$each": data["tags"] }},
                "$set" :{
                    "rank": rank,
                    "danger_level" : categorize,
                    "updated_at":datetime.now(),
                    "damaged_users" :  damaged_users},
                
                "$setOnInsert" : {
                    "team_status" : TeamStatus.NO_TEAM_ON_SITE.formate_name,
                    "location" : data["location"],
                    "num_members":15,
                    "team": [],
                    }}
        return self.update(
            filter = {"location._id" : data["location"]["_id"]},
            updated_data = update,
            upsert=True)
    
    def update_team_status(self, data):
        action=TeamStatus[data["status"].upper().replace(" ","_")]
        query , updated_data, upsert=None,None,True
        if(action ==TeamStatus.TEAM_HANDLED_SITE):
            query , updated_data = self._mark_as_handled(data)
        if(action ==TeamStatus.TEAM_NEED_BACKUP):
            query , updated_data = self._request_assistance(data)
        if(action ==TeamStatus.TEAM_ON_SITE):
            query , updated_data = self._add_team_member(data)
            upsert = False
        return self.update(query,updated_data,upsert)
    
    def _add_team_member(self, data):
        id = ObjectId(data["id"])
        location = ObjectId(data["location_id"])
        rank, damaged_user = self.calculate_rank(
            id= location ,
            team_status= TeamStatus.TEAM_ON_SITE.code
        )
        danger_level = self.categorize_situation(rank)
        print(rank)
        skills = profiles.get_skills(data["user"])
        query= {
               "_id":id,
               "team.user": {"$ne":data["user"]},
               "$expr":{"$lt":[{"$size":"$team"},"$num_members"]}}
        data= {
            "$set" : {
            "damaged_users" : damaged_user,
            "rank" : rank,
            "danger_level" : danger_level,
            "team_status" :TeamStatus.TEAM_ON_SITE.formate_name},
                "$addToSet" : {
                   "team":
                       {"user":data["user"],
                        "role":skills,
                        "joined_at": datetime.now()}}}
        return query,data
    
    def _request_assistance(self, data):
        query = {"_id" : ObjectId(data["id"])}
        rank, damaged_users = self.calculate_rank(
            id = ObjectId(data["location_id"]),
            team_status= TeamStatus.TEAM_NEED_BACKUP.code)
        print(rank)
        data = {
            "$inc":{
                "num_members":10
                },
            "$set":{
                "rank" : rank,
                "damaged_users" : damaged_users,
                "team_status" : TeamStatus.TEAM_NEED_BACKUP.formate_name,}}
               
        return query,data
        
    def _mark_as_handled(self, data):
        print(data)
        query = {"_id" : ObjectId(data["id"])}
        data = {"$set":{
            "tags" : [],
            "team_status" :TeamStatus.TEAM_ON_SITE.formate_name,
            "rank" : TeamStatus.TEAM_HANDLED_SITE.code,
            "danger_level" : "Under Control"}}
        return query,data
        
    def get_nearby_alerts(self, skills, coordinates, max_distance=5000, limit=50):
        pipeline = [
            {
            "$geoNear": {
                "near": {
                    "type": "Point",
                    "coordinates": coordinates
                },
                "distanceField": "distance",  
                # "maxDistance": max_distance,  
                "spherical": True,
                "key" : "location.coordinates"  ,
                "query": {"tags": {"$in": skills}}
            }
        }, 
       
        {
            "$sort": {
                "rank": -1,
                "distance": 1,
                "updated_at":1,
                "member_count": 1, 
            }
        },
        {
            "$project": {
                "_id": 1,
                "team_status": 1,
                "distance": 1,
                "location" :1,
                "danger_level" : 1,
                "tags": 1,
                "updated_at":1,
                "damaged_users":1,
                "total_count" : 1,
                "rank":1,
                "num_members" :1,
                "team" : 1
            }
        }
    ]
        
        return  self.aggregate(pipeline)


resqAlerts = AlertManager(collection_name="resq_alerts")

resqAlerts.create_indexes([
    ( "coordinates", "2dsphere" ), 
    ("team_status", -1),
    ("avg_danger", -1),
    ("tags", 1),  
    ("last_updated", -1)  
])