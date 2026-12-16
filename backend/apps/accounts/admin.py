from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):

    list_display = (
        "id",
        "username",
        "email",
        "alternate_email",
        "enrollment",
        "role",
        "is_active",
        "is_staff",
    )

    list_filter = (
        "role",
        "is_active",
        "is_staff",
    )

    search_fields = (
        "username",
        "first_name",
        "last_name",
        "email",
        "alternate_email",
        "enrollment",
    )

    ordering = ("id",)

    fieldsets = DjangoUserAdmin.fieldsets + (
        (
            "LabLogbook",
            {
                "fields": (
                    "role",
                    "alternate_email",
                    "enrollment",
                )
            },
        ),
    )

    add_fieldsets = DjangoUserAdmin.add_fieldsets + (
        (
            "LabLogbook",
            {
                "fields": (
                    "role",
                    "alternate_email",
                    "enrollment",
                )
            },
        ),
    )
