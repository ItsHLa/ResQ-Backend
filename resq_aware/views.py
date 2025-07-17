from bson import ObjectId
from django.shortcuts import render
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from resq_aware.serializers import FirstAidModuleSerializer, SaftyModuleSerializer
from utils.usgs_helper import SyriaEarthquakeFetcher
from .models import firstAid,saftyTips
from utils.status import Status
# Create your views here.

class SaftyModulesView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request, *args, **kwargs):
        tips = saftyTips.find({})
        serializer = SaftyModuleSerializer(tips, many=True)
        return Response(serializer.data,status=Status.OK)
    
    
    
class FirstAidModulesView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request, *args, **kwargs):
        aids = firstAid.find({})
        serializer = FirstAidModuleSerializer(aids, many=True)
        return Response(serializer.data,status=Status.OK)
    
class EarthquakeNewsView(APIView):
    # permission_classes = [IsAuthenticated]
    def get(self, request, *args, **kwargs):
        news = SyriaEarthquakeFetcher.get_news()
        
        return Response(news,status=Status.OK)
 