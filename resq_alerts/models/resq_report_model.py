from mongo_utils.pymongo_manager import PyMongoManager
from datetime import datetime



class ReportManager(PyMongoManager):
    
    def create_report(self, data):
        return self.create({
            "user": data["user"],
            "report_danger_level" : data["report_danger_level"],
            "sent_at" : datetime.now(),
            "status" : "Pending",
            "trusted" : data["trusted"],
            "location_id" : data["location_id"],
            "emergency_type" : data["emergency_type"]
        })
    
    def get_avg(self,id):
        pipeline = [
            {
                "$match" : {
                "location_id" :id,
                "trusted" : True
            }},{
                "$group":{
                    "_id" : None,
                    "avg_danger" : {"$avg" :"$report_danger_level"}
                }
            }
        ]
        result = list(self.aggregate(pipeline))
        return result[0] if result else {"avg_danger": 0}
    
    def get_reporters_count(self, id, user_to_exclude):
       return len(self.collection.distinct("user", {
    "location_id": id,
    "user": {"$ne": user_to_exclude}
}))
    
    
    def get_damage_user(self,id):
       
        return  len(self.find({"location_id" : id}).distinct("user"))
    
resqReports = ReportManager(collection_name="resq_reports")