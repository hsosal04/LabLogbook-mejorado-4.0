
from django.db import migrations


def copy_activities_to_history(apps, schema_editor):
    Activity = apps.get_model('activities', 'Activity')
    ActivityHistory = apps.get_model('activities', 'ActivityHistory')

    database = schema_editor.connection.alias

    activities = Activity.objects.using(database).all().iterator()

    for activity in activities:
        ActivityHistory.objects.using(database).update_or_create(
            original_id=activity.pk,
            defaults={
                'description': activity.description or '',
                'status': activity.status or '',
                'original_created_at': activity.created_at,
                'original_updated_at': activity.updated_at,
                'original_lab_id': activity.lab_id,
                'activity_date': activity.activity_date,
                'class_time': activity.class_time or '',
                'original_created_by_id': activity.created_by_id,
                'entry_time': activity.entry_time,
                'exit_time': activity.exit_time,
                'first_name': activity.first_name or '',
                'last_name': activity.last_name or '',
                'nrc': activity.nrc or '',
                'resolved_at': activity.resolved_at,
                'original_resolved_by_id': activity.resolved_by_id,
                'student_code': activity.student_code or '',
                'subject_name': activity.subject_name or '',
                'record_type': activity.record_type or '',
            }
        )


class Migration(migrations.Migration):

    dependencies = [
        ('activities', '0004_create_activity_history'),
    ]

    operations = [
        migrations.RunPython(
            copy_activities_to_history,
            reverse_code=migrations.RunPython.noop,
        ),
    ]
