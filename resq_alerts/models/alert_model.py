from datetime import datetime
from enum import Enum
import numpy as np
from authenticate.models import User
from profiles.models import profiles
from bson import ObjectId
from mongo_utils.pymongo_manager import PyMongoManager
from .resq_report_model  import resqReports
from .emergency_type_models  import resqEmergency
from profiles.models import profiles
import math 



class TeamStatus(Enum):
    TEAM_HANDLED_SITE = 0
    TEAM_ON_SITE = 1
    TEAM_NEED_BACKUP = 1.5
    NO_TEAM_ON_SITE = 0.5
    def __init__(self, code):
        self.code = code
        
    @property
    def formate_name(self):
        return self.name.replace("_", " ").title() 

class AlertManager(PyMongoManager):

    def calculate_rank(self, id, team_status):
    # 1. Normalize avg_danger between [0-1]
        avg_danger = resqReports.get_avg(id=id).get("avg_danger", 0)
        danger_norm = (avg_danger )/4
        
    # 2. Calculate damaged_users and normalize it
        damaged_users = len(profiles.find({"last_location": id, "status":{"$in" : ["Unknown","Unsafe"]}}).distinct("user_id"))
        total_users = User.objects.all().count()
        users_norm = damaged_users /total_users 
        team_norm = team_status/1.5
        
    # 3. Calculate Rank weight 40%  for danger 50% for users 10% for team status
        rank_norm = (danger_norm * 0.4) + (users_norm * 0.5) + (team_norm * 0.1)
        rank = round(rank_norm * 10, 2)
        return rank, str(damaged_users)  
     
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
            "status": {"$in": ["Unknown", "Unsafe"]}}},
        {"$project": {
            "_id" : 1,
            "last_location" : 1,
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
        report_status = None
        if(action ==TeamStatus.TEAM_HANDLED_SITE):
            query , updated_data = self._mark_as_handled(data)
            report_status = "Resolved"
        if(action ==TeamStatus.TEAM_NEED_BACKUP):
            query , updated_data = self._request_assistance(data)
        if(action ==TeamStatus.TEAM_ON_SITE):
            report_status = "Acknowledged"
            query , updated_data = self._add_team_member(data)
            upsert = False
        if report_status:
            resqReports.update_all(
            {"location_id":ObjectId(data["location_id"])},{
            "$set" :{"status" : report_status}})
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
                "maxDistance": max_distance,  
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