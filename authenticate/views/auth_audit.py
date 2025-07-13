from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from authenticate.serializers.auth_audit_serializer import AuthAuditingSerializer
from authenticate.utils.auth_audit import AuthAuditing
from utils.status import Status

# Create your views here.

class AuditAuthView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        user = request.user
        audits = AuthAuditing.objects.filter(user=user)
        serializer = AuthAuditingSerializer(audits, many=True)
        return Response(serializer.data, status=Status.OK)


