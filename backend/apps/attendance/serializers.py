from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Attendance

User = get_user_model()


class AttendanceSerializer(serializers.ModelSerializer):

    user_name = serializers.SerializerMethodField()
    lab_name = serializers.CharField(
        source='lab.name',
        read_only=True
    )

    duration_minutes = serializers.SerializerMethodField()

    user = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(role='STUDENT'),
        required=False
    )

    class Meta:
        model = Attendance

        fields = [
            'id',
            'user',
            'user_name',
            'lab',
            'lab_name',
            'created_by',
            'entry_time',
            'exit_time',
            'status',
            'duration_minutes',
        ]

        read_only_fields = [
            'id',
            'created_by',
            'exit_time',
            'status',
            'user_name',
            'lab_name',
            'duration_minutes',
        ]

    def get_user_name(self, obj):
        return (
            obj.user.get_full_name()
            or obj.user.username
        )

    def get_duration_minutes(self, obj):
        if not obj.exit_time:
            return None

        difference = obj.exit_time - obj.entry_time

        return int(difference.total_seconds() // 60)

    def validate(self, attrs):

        request = self.context.get('request')

        if not request:
            return attrs

        user = request.user
        lab = attrs.get(
            'lab',
            getattr(self.instance, 'lab', None)
        )

        if user.role not in {'ADMIN', 'SUPERVISOR'}:
            raise serializers.ValidationError(
                'Solo el administrador y el supervisor '
                'pueden registrar asistencias.'
            )

        if user.role == 'SUPERVISOR' and lab:
            if not lab.supervisors.filter(
                id=user.id
            ).exists():
                raise serializers.ValidationError({
                    'lab': (
                        'No puede registrar asistencias '
                        'en un laboratorio no asignado.'
                    )
                })

        entry_time = attrs.get(
            'entry_time',
            getattr(self.instance, 'entry_time', None)
        )

        exit_time = attrs.get(
            'exit_time',
            getattr(self.instance, 'exit_time', None)
        )

        if entry_time and exit_time:
            if exit_time <= entry_time:
                raise serializers.ValidationError({
                    'exit_time': (
                        'La salida debe ser posterior '
                        'a la entrada.'
                    )
                })

        return attrs
