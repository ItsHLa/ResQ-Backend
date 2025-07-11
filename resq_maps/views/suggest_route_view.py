import asyncio
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from resq_maps.serializers import ClosestPathSerializer
from resq_maps.route_finder import  SuggestPlaces
from utils.status import Status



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
