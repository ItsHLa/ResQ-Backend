from mongo_utils.pymongo_manager import PyMongoManager



class EmergencyTypeManager(PyMongoManager):
    
    def get_emergency_type_by_code(self,code):
        return self.find({"emergency_code" : code}).distinct("emergency_type")
    

    
    def get_emergency_type(self, data):
        
        pipeline = [
            {
                "$match": {
                "emergency_type": {"$in": data["emergency_type"]}
            }},
        {
            "$group": {
                "_id": None,  
                "total_danger": {"$avg": "$emergency_code"},
                "all_tags" : {"$push" : "$tags"}
            }
        },
        {
            "$project": {
                "total_danger" : 1,
                "tags" : {"$setUnion": {"$reduce": {
            "input": "$all_tags",
            "initialValue": [],
            "in": {"$concatArrays": ["$$value", "$$this"]}
        }}}
              
            }
        }
    ]


        return list(self.aggregate(pipeline))[0]
    

resqEmergency = EmergencyTypeManager(collection_name="resq_alert_config")


