from bson import ObjectId
from django.shortcuts import render
from rest_framework.response import Response
from rest_framework.views import APIView

from resq_aware.serializers import FirstAidModuleSerializer, SaftyModuleSerializer
from .models import firstAid,saftyTips
from utils.status import Status
# Create your views here.

class SaftyModulesView(APIView):
    
    def get(self, request, *args, **kwargs):
        tips = saftyTips.find({},{
            "_id" : 1,
            "phase" : 1,
            "image" : 1,
            "about" : 1,
            "description" : 1
        })
        serializer = SaftyModuleSerializer(tips, many=True)
        return Response(serializer.data,status=Status.OK)
    
   
class SaftyModuleInfosView(APIView):
    
    def get(self, request, id, *args, **kwargs):
        tips = saftyTips.find_one(query={"_id" : ObjectId(id)})
        if not tips:
            return Response({"error": "Not Found"},status=Status.NOT_FOUND)
        serializer = SaftyModuleSerializer(tips, many=False)
        return Response(serializer.data,status=Status.OK)
    
    
class FirstAidModulesView(APIView):
    
    def get(self, request, *args, **kwargs):
        aids = firstAid.find({},{
            "_id" : 1,
            "topic" : 1})
        serializer = FirstAidModuleSerializer(aids, many=True)
        return Response(serializer.data,status=Status.OK)
    
    
class FirstAidInfoModulesView(APIView):
    def get(self, request, id, *args, **kwargs):
        aid = firstAid.find_one(query={"_id" : ObjectId(id)})
        if not aid:
            return Response({"error": "Not Found"},status=Status.NOT_FOUND)
        serializer = FirstAidModuleSerializer(aid, many=False)
        return Response(serializer.data,status=Status.OK)
    