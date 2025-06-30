from django.conf import settings
from django.dispatch import receiver
from django.db.models.signals import post_save
from authenticate.models import User
from mongo_utils.pymongo_manager import PyMongoManager

class ProfileManager(PyMongoManager):
    
    def add_close_circule(self, user_id, data):
        return self.update(
            filter={"user_id" : user_id},
            updated_data={
                "$addToSet":{
                    "close_circule" : {"$each" : data["close_circule"]}
                }
            }
        )
    
    
    def get_skills(self,user_id):
        skills = self.find_one(
            query={"user_id" : user_id,},
            projection={"skills" : 1})
        return skills["skills"]
    
profiles = ProfileManager(collection_name="profiles")
resqTeams = ProfileManager(collection_name="resq_teams")
@receiver(post_save, sender=User)
def create_profile(sender, created, instance, **kwargs):
    if created :
        file_url = f"{settings.MEDIA_URL}profile/default_profile.jpg"
        data = {
            "user_id":instance.id,
            "profile_pictures":[file_url],
            "is_marked_safe" : False,
            "close_circule" : []}
        profiles.create(data)
