from mongo_utils.pymongo_manager import PyMongoManager
from datetime import datetime
from bson import ObjectId


class ReportManager(PyMongoManager):
    
    def get_avg(self,id):
        pipline = [
            {
                "$match" : {
                "location_id" :id
            }},{
                "$group":{
                    "_id" : None,
                    "avg_danger" : {"$avg" :"$report_danger_level"}
                }
            }
        ]
        return list(self.aggregate(pipline))[0]
    
    def get_damage_user(self,id):
       
        return  len(self.find({"location_id" : id}).distinct("user"))
    
    def create(self, data):
        update={
            "$inc":{
                "report_danger_level" : data["report_danger_level"],
            },
            "$addToSet" :{
                "emergency_type" : {"$each" : data["emergency_type"]}
            },
            "$set" : {
                "updated_at" :datetime.now() },
            "$setOnInsert":{
                "location_id" : data["location_id"],
                "user" : data["user"],
                "created_at" : datetime.now()
            }
        }
        return self.update(
            {
                "location_id" : data["location_id"],
                "user" : data["user"]},
            update
        )

resqReports = ReportManager(collection_name="resq_reports")