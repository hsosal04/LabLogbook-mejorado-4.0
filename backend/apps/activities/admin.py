from django.contrib import admin

from .models import Activity, ActivityHistory


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'lab',
        'activity_date',
        'activity_time',
        'duration_minutes',
        'status',
        'created_by',
    )

    list_filter = (
        'status',
        'activity_date',
        'lab',
    )

    search_fields = (
        'description',
        'created_by__username',
    )


@admin.register(ActivityHistory)
class ActivityHistoryAdmin(admin.ModelAdmin):

    list_display = (
        'original_id',
        'first_name',
        'last_name',
        'student_code',
        'record_type',
        'status',
        'activity_date',
    )

    list_filter = (
        'record_type',
        'status',
        'activity_date',
    )

    search_fields = (
        'first_name',
        'last_name',
        'student_code',
        'nrc',
        'description',
    )

    readonly_fields = tuple(
        field.name
        for field in ActivityHistory._meta.fields
    )
