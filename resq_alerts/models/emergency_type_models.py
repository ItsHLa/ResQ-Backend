from mongo_utils.pymongo_manager import PyMongoManager



class EmergencyTypeManager(PyMongoManager):
    
  def get_emergency_type(self, data):
    pipeline = [
        {
            "$match": {
                "emergency_type": {"$in": data["emergency_type"]}
            }
        },
        {
            "$group": {
                "_id": None,  
                "emergency_types": {"$addToSet": "$emergency_type"},
                "total_danger": {"$sum": "$emergency_code"},
                "total_alerts": {"$sum": 1}, 
                "all_tags": {"$push": "$tags"}
            }
        },
        {
            "$project": {
                "emergency_types": 1,
                "danger_level": {
                    "$cond": [
                        {"$eq": ["$total_alerts", 0]},  # تبسيط شرط if
                        0,
                        {"$divide": ["$total_danger", "$total_alerts"]}
                    ]
                },
                "tags": {
                    "$reduce": {
                        "input": "$all_tags",
                        "initialValue": [],
                        "in": {
                            "$setUnion": ["$$value", "$$this"]  
                        }
                    }
                }
            }
        }
    ]


    result = next(self.aggregate(pipeline), {
        "emergency_types": [],
        "danger_level": 0,
        "tags": []
    })

    result["danger_level"] = float(result.get("danger_level", 0))
    
    return result

resqEmergency = EmergencyTypeManager(collection_name="resq_alert_config")


