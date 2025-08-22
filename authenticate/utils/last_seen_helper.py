from django.utils import timezone
from datetime import timedelta

from authenticate.models import User



class LastSeenHelper:
    def update(user):
        now = timezone.now()
        if not user.last_seen or (now - user.last_seen) > timedelta(minutes=1):
                User.objects.filter(pk = user.id).update(last_seen = now)