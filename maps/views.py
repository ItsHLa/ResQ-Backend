import asyncio
from rest_framework.views import APIView
from rest_framework.response import Response

from .route_finder import RouteFinder
from .models import PlacesManager 
from utils.status import Status

from .serializers import SuggestPathSerializer


class SuggestPlacesView(APIView):    
    def post(self, request, place, *args, **kwargs):
        data = request.data
        serializer = SuggestPathSerializer(data = data)
        if serializer.is_valid():
            paths = []
            start = [float(serializer.validated_data['lon']),float(serializer.validated_data['lat'])]
            goals = PlacesManager.get_data(start,place)
            finder = RouteFinder(start,goals)
            paths = asyncio.run(finder.find_path_async())       
            return Response({place : paths},status=Status.OK)
        return Response(serializer.errors,status=Status.BAD_REQUEST)
