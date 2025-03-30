from rest_framework import serializers
from bson import ObjectId

class ObjectIdField(serializers.Field):
    """Custom serializer field to validate and convert MongoDB ObjectId."""

    def to_internal_value(self, data):
        """Convert string to ObjectId for internal use."""
        if not ObjectId.is_valid(data):
            raise serializers.ValidationError("Invalid ObjectId format")
        return ObjectId(data)  # Convert string to ObjectId

    def to_representation(self, value):
        """Convert ObjectId to string for response."""
        return str(value) if isinstance(value, ObjectId) else value
