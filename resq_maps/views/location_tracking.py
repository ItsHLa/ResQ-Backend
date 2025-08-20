import asyncio
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from resq_maps.models import resqPlaces
from resq_maps.serializers import SuggestPathSerializer
from resq_maps.route_finder import  SuggestPlaces
from utils.status import Status

class LocationTrackingView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        data = request.data
        user_id = request.user.id
        serializer = LocationTrackingSerializer(data=data)
        if serializer.is_valid():
            serializer.validated_data["user_id"] = user_id
            serializer.save()
            return Response({"msg":"Success"},status=Status.OK)
        else:
            return Response({"error":"Failed"},status=Status.BAD_REQUEST)