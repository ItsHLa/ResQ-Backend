import asyncio
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import resqPlaces

from resq_maps.serializers import ClosestPathSerializer, SuggestPathSerializer

from .route_finder import  SuggestPlaces
from utils.status import Status

class SuggestPlacesView(APIView):    
    permission_classes = [IsAuthenticated]
    def get(self, request, *args, **kwargs):
        types = resqPlaces.get_places_types()
        return Response({"types" : types},status=Status.OK)
    
    def post(self, request, *args, **kwargs):
        type = request.query_params.get('type')
        print(type)
        data = request.data
        serializer = SuggestPathSerializer(data = data)
        if serializer.is_valid():
            nearts = list(resqPlaces.get_nearby_places(
            coordinates=serializer.validated_data,
            place_type=type))
            finder = SuggestPlaces(
                start=serializer.validated_data,
                end=nearts)
            paths = asyncio.run(finder.find_path_async())       
            return Response( paths,status=Status.OK)
        return Response(serializer.errors,status=Status.BAD_REQUEST)



class SuggestClosestRouteView(APIView):
    permission_classes = [IsAuthenticated]    
    def post(self, request, *args, **kwargs):
        data = request.data
        serializer = ClosestPathSerializer(data = data)
        if serializer.is_valid():
            start = serializer.validated_data["start"]
            end = [serializer.validated_data["end"]]
            finder = SuggestPlaces(
                start=start,
                end=end)
            path = asyncio.run(finder.find_path_async()) 
            return Response(path[0],status=Status.OK)
        return Response(serializer.errors,status=Status.BAD_REQUEST)
