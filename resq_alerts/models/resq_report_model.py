from mongo_utils.pymongo_manager import PyMongoManager
from datetime import datetime


class ReportManager(PyMongoManager):
    
    def create(self, data):
        update={
            "$addToSet" :{
                "emergency_type" : {"$each" : data["emergency_type"]}
            },
            "$set" : {"updated_at" :datetime.now() },
            "$setOnInsert":{
                "location_id" : data["location_id"],
                "user" : data["user"],
                "created_at" : datetime.now()
            }
        }
        return self.update(
            {"user" : data["user"]},
            update
        )

resqReports = ReportManager(collection_name="resq_reports")