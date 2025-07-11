from rest_framework import serializers

from authenticate.models import User
from authenticate.utils.password_history import PasswordManager
from utils.status import Status
class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True,required=True)
    new_password = serializers.CharField(write_only=True,required=True)

    def validate_password(self, user, validated_data):
        """Main validation logic"""
        new_password = validated_data['new_password']
        
        # 1. Check password complexity
        if not PasswordManager.validate_new_password(new_password):
            raise serializers.ValidationError({
                'new_password': "Your password must include: at least 8 characters with a mix of uppercase and lowercase letters, numbers, and special symbols"},code=Status.BAD_REQUEST)
            
        # 2. Verify current password
        if not user.check_password(validated_data['current_password']):
            raise serializers.ValidationError({
                'error': 'The current password is incorrect'
            },code=Status.BAD_REQUEST)
            
        # 3. Check password change frequency
        if PasswordManager.check_lock(user):
            raise serializers.ValidationError({
                'error': 'Password cannot be changed more than once every 30 days'
            },code=Status.BAD_REQUEST)
            
        # 4. Check password history
        if PasswordManager.is_password_in_history(user, new_password):
            raise serializers.ValidationError({
                'error': 'Cannot reuse any of your last 5 passwords'
            },code=Status.BAD_REQUEST)
            
        return True

    def save(self, user, new_password):
        """Update password after validation"""
        try:
            value = User.objects.change_password(user, new_password)
            return value 
        except Exception as e:
            # logger.error(f"Password change failed for {user}: {str(e)}")
            return False
