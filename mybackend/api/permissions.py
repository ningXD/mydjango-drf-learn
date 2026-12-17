# 基于 Django 组权限的 DRF 权限类：读查 view_xxx，增查 add_xxx，改查 change_xxx，删查 delete_xxx
from rest_framework.permissions import DjangoModelPermissions


class GroupModelPermissions(DjangoModelPermissions):
    # 父类默认 GET 不查权限，这里补上「读要有 view_xxx」
    perms_map = {
        "GET": ["%(app_label)s.view_%(model_name)s"],
        "OPTIONS": [],
        "HEAD": ["%(app_label)s.view_%(model_name)s"],
        "POST": ["%(app_label)s.add_%(model_name)s"],
        "PUT": ["%(app_label)s.change_%(model_name)s"],
        "PATCH": ["%(app_label)s.change_%(model_name)s"],
        "DELETE": ["%(app_label)s.delete_%(model_name)s"],
    }
