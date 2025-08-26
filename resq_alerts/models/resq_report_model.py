from mongo_utils.pymongo_manager import PyMongoManager
from datetime import datetime



class ReportManager(PyMongoManager):
    
    def create_report(self, data):
        return self.create({
            "user": data["user"],
            "report_danger_level" : data["report_danger_level"],
            "sent_at" : datetime.now(),
            "status" : "Pending",
            "location_id" : data["location_id"],
            "emergency_type" : data["emergency_type"]
        })
    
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
        print(list(self.aggregate(pipline)))
        return list(self.aggregate(pipline))[0]
    
    def get_damage_user(self,id):
       
        return  len(self.find({"location_id" : id}).distinct("user"))
    
    

resqReports = ReportManager(collection_name="resq_reports")