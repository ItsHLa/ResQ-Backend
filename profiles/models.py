from django.db import models

from mongo_utils.pymongo_manager import PyMongoManager

# Create your models here.

profiles = PyMongoManager("profiles")