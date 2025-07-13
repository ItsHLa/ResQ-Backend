from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from authenticate.serializers.logout_serializer import LogOutSerializer
from authenticate.utils.tokens import JWTTokens

from utils.status import Status



class LogOutView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request, *args, **kwargs):
        user = request.user
        refresh = request.data
        serializer = LogOutSerializer(data=refresh)
        if serializer.is_valid():
            
            # blacklist token
            JWTTokens.blacklist_token(refresh['refresh'])
            audit = serializer.audit_log_out(user=user,request=request)
            if not audit:
                    return Response("Something Went Wrong, Try Again Later...", status=Status.BAD_REQUEST)
            return Response({"msg" : "You have logged Out ,its sad to see you go"}, status=Status.OK)
        return Response(serializer.errors, status=Status.OK)

    

