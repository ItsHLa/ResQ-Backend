from django.db import models
from mongo_utils.pymongo_manager import PyMongoManager
# Create your models here.

saftyTips = PyMongoManager(collection_name="resq_safty_tips")

firstAid = PyMongoManager(collection_name="resq_first_aid")