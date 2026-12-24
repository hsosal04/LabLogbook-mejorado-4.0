from datetime import datetime, timedelta

from django.utils import timezone
from rest_framework import serializers

from .models import Activity
from apps.attendance.models import Attendance


class ActivitySerializer(serializers.ModelSerializer):

    lab_name = serializers.CharField(
        source='lab.name',
        read_only=True
    )

    created_by_name = serializers.SerializerMethodField()

    attendance_detail = serializers.SerializerMethodField()

    class Meta:
        model = Activity

        fields = [
            'id',
            'lab',
            'lab_name',
            'attendance',
            'attendance_detail',
            'activity_date',
            'activity_time',
            'description',
            'duration_minutes',
            'status',
            'created_by',
            'created_by_name',
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'created_by',
            'created_by_name',
            'created_at',
            'updated_at',
        ]

    def get_created_by_name(self, obj):
        if not obj.created_by:
            return None

        return (
            obj.created_by.get_full_name()
            or obj.created_by.username
        )

    def get_attendance_detail(self, obj):
        if not obj.attendance:
            return None

        return {
            'id': obj.attendance.id,
            'user': (
                obj.attendance.user.get_full_name()
                or obj.attendance.user.username
            ),
            'lab': obj.attendance.lab.name,
            'entry_time': obj.attendance.entry_time,
            'exit_time': obj.attendance.exit_time,
            'status': obj.attendance.status,
        }

    def validate_description(self, value):
        value = (value or '').strip()

        if not value:
            raise serializers.ValidationError(
                'La descripción de la actividad es obligatoria.'
            )

        if len(value) < 5:
            raise serializers.ValidationError(
                'La descripción debe contener al menos 5 caracteres.'
            )

        return value

    def validate_duration_minutes(self, value):
        if value is None or value <= 0:
            raise serializers.ValidationError(
                'La duración debe ser mayor que cero.'
            )

        return value

    def validate_status(self, value):
        allowed_statuses = {
            Activity.Status.PENDING,
            Activity.Status.COMPLETED,
        }

        if value not in allowed_statuses:
            raise serializers.ValidationError(
                'El estado debe ser Pendiente o Completa.'
            )

        return value

    def validate(self, attrs):
        request = self.context.get('request')
        user = getattr(request, 'user', None)

        if not user or not user.is_authenticated:
            raise serializers.ValidationError(
                'Debes iniciar sesión para registrar una actividad.'
            )

        # Solo Administrador y Supervisor pueden registrar actividades.
        if self.instance is None:
            if user.role not in {'ADMIN', 'SUPERVISOR'}:
                raise serializers.ValidationError(
                    'Solo el administrador o supervisor puede registrar actividades.'
                )

        attendance = attrs.get(
            'attendance',
            getattr(self.instance, 'attendance', None)
        )

        lab = attrs.get(
            'lab',
            getattr(self.instance, 'lab', None)
        )

        activity_date = attrs.get(
            'activity_date',
            getattr(self.instance, 'activity_date', None)
        )

        activity_time = attrs.get(
            'activity_time',
            getattr(self.instance, 'activity_time', None)
        )

        duration = attrs.get(
            'duration_minutes',
            getattr(self.instance, 'duration_minutes', None)
        )

        if not lab:
            raise serializers.ValidationError({
                'lab': 'Debes seleccionar un laboratorio.'
            })

        # El Supervisor solamente puede registrar actividades
        # en laboratorios que tiene asignados.
        if user.role == 'SUPERVISOR':
            if not lab.supervisors.filter(pk=user.pk).exists():
                raise serializers.ValidationError({
                    'lab': (
                        'No puedes registrar actividades en un '
                        'laboratorio que no tienes asignado.'
                    )
                })

        if not activity_date or not activity_time or duration is None:
            raise serializers.ValidationError(
                'La fecha, hora de inicio y duración son obligatorias.'
            )

        if duration <= 0:
            raise serializers.ValidationError({
                'duration_minutes': 'La duración debe ser mayor que cero.'
            })

        # Validar días laborales: lunes a viernes.
        if activity_date.weekday() >= 5:
            raise serializers.ValidationError({
                'activity_date': (
                    'No se pueden registrar actividades '
                    'durante los fines de semana.'
                )
            })

        # Construir fecha y hora de inicio.
        start_naive = datetime.combine(
            activity_date,
            activity_time
        )

        current_tz = timezone.get_current_timezone()

        start_time = timezone.make_aware(
            start_naive,
            current_tz
        )

        end_time = start_time + timedelta(
            minutes=duration
        )

        # Horario institucional: 07:00 a 19:00.
        opening_time = timezone.make_aware(
            datetime.combine(
                activity_date,
                datetime.strptime('07:00', '%H:%M').time()
            ),
            current_tz
        )

        closing_time = timezone.make_aware(
            datetime.combine(
                activity_date,
                datetime.strptime('19:00', '%H:%M').time()
            ),
            current_tz
        )

        if start_time < opening_time:
            raise serializers.ValidationError({
                'activity_time': (
                    'Las actividades no pueden comenzar antes de las 07:00.'
                )
            })

        if end_time > closing_time:
            raise serializers.ValidationError({
                'duration_minutes': (
                    'La actividad debe finalizar después de las 19:00.'
                )
            })

        # Validar asistencia asociada, cuando exista.
        if attendance:

            if attendance.lab_id != lab.id:
                raise serializers.ValidationError({
                    'attendance': (
                        'La asistencia seleccionada debe pertenecer '
                        'al mismo laboratorio de la actividad.'
                    )
                })

            if user.role == 'SUPERVISOR':
                if not attendance.lab.supervisors.filter(
                    pk=user.pk
                ).exists():
                    raise serializers.ValidationError({
                        'attendance': (
                            'No puedes relacionar una asistencia de '
                            'un laboratorio que no tienes asignado.'
                        )
                    })

            if attendance.status == Attendance.Status.CANCELLED:
                raise serializers.ValidationError({
                    'attendance': (
                        'No puedes asociar una actividad a una '
                        'asistencia cancelada.'
                    )
                })

            if not attendance.entry_time:
                raise serializers.ValidationError({
                    'attendance': (
                        'La asistencia seleccionada todavía no tiene '
                        'una entrada registrada.'
                    )
                })

            if start_time < attendance.entry_time:
                raise serializers.ValidationError({
                    'activity_time': (
                        'La actividad no puede comenzar antes '
                        'de la entrada registrada.'
                    )
                })

            attendance_end = (
                attendance.exit_time
                or timezone.now()
            )

            if end_time > attendance_end:
                raise serializers.ValidationError({
                    'duration_minutes': (
                        'La actividad debe finalizar dentro '
                        'del intervalo de la asistencia.'
                    )
                })

        return attrs
