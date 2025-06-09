from django.conf import settings
from django.dispatch import receiver
from django.db.models.signals import post_save
from authenticate.models import User
from mongo_utils.pymongo_manager import PyMongoManager

class ProfileManager(PyMongoManager):
    
    def get_skills(self,user_id):
        pipeline = [
        {"$match": {"user_id": user_id}},
        {"$project": {
            "skill_types": {
            "$map": {
                "input": "$skills",
                "as": "skill",
                "in": "$$skill.type"
            }}}}]

        result = next(self.aggregate(pipeline), None)
        skills = result["skill_types"] if result else []
        return list(skills)
    
profiles = ProfileManager(collection_name="profiles")

@receiver(post_save, sender=User)
def create_profile(sender, created, instance, **kwargs):
    if created :
        file_url = f"{settings.MEDIA_URL}profile/default_profile.jpg"
        data = {
            "user_id":instance.id,
            "profile_pictures":[file_url]}
        profiles.create(data)
