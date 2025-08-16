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
    
    

resqReports = ReportManager(collection_name="resq_reports")