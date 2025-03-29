from abc import ABC
from django.contrib.auth.models import Group


class Role(ABC):
    
    roles = ("emergency","user")
    
    @classmethod
    def set_role(cls, user, name):
        if name in cls.roles:
            (group, created) = Group.objects.get_or_create(name = name)
            group.user_set.add(user)