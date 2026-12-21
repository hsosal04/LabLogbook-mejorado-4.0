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

    # El usuario se obtiene de la sesión autenticada.
    # No se permite elegir a otra persona.
    user = serializers.PrimaryKeyRelatedField(
        read_only=True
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
            'user',
            'created_by',
            'entry_time',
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

        if not request or not request.user.is_authenticated:
            raise serializers.ValidationError(
                'Debes iniciar sesión para registrar asistencia.'
            )

        user = request.user

        lab = attrs.get(
            'lab',
            getattr(self.instance, 'lab', None)
        )

        # Profesor y Estudiante solamente pueden
        # registrar su propia asistencia.
        if user.role in {'PROFESSOR', 'STUDENT'}:

            if self.instance:
                raise serializers.ValidationError(
                    'No puedes modificar registros de asistencia.'
                )

            if not lab:
                raise serializers.ValidationError({
                    'lab': 'Debes seleccionar un laboratorio.'
                })

        # Administrador y Supervisor no pueden
        # utilizar este serializador para modificar asistencias.
        elif user.role in {'ADMIN', 'SUPERVISOR'}:

            if self.instance:
                raise serializers.ValidationError(
                    'No puedes modificar directamente una asistencia.'
                )

        else:
            raise serializers.ValidationError(
                'No tienes permisos para registrar asistencias.'
            )

        # El Supervisor solamente puede operar
        # en los laboratorios que tiene asignados.
        if user.role == 'SUPERVISOR' and lab:
            if not lab.supervisors.filter(
                id=user.id
            ).exists():
                raise serializers.ValidationError({
                    'lab': (
                        'No puedes acceder a un laboratorio '
                        'que no tienes asignado.'
                    )
                })

        return attrs
