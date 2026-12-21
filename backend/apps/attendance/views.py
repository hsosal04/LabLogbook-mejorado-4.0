from django.db import IntegrityError, transaction
from django.utils import timezone

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import (
    PermissionDenied,
    ValidationError
)
from rest_framework.permissions import BasePermission, SAFE_METHODS
from rest_framework.response import Response

from .models import Attendance
from .serializers import AttendanceSerializer


class AttendanceRolePermission(BasePermission):

    def has_permission(self, request, view):

        if not request.user.is_authenticated:
            return False

        return request.user.role in {
            'ADMIN',
            'SUPERVISOR',
            'PROFESSOR',
            'STUDENT'
        }


class AttendanceViewSet(viewsets.ModelViewSet):

    queryset = Attendance.objects.select_related(
        'user',
        'lab',
        'created_by'
    ).all()

    serializer_class = AttendanceSerializer
    permission_classes = [AttendanceRolePermission]

    http_method_names = [
        'get',
        'post',
        'delete',
        'head',
        'options'
    ]

    def get_queryset(self):

        user = self.request.user
        qs = self.queryset

        if user.role == 'ADMIN':
            return qs

        if user.role == 'SUPERVISOR':
            return qs.filter(lab__supervisors=user)

        if user.role in {'STUDENT', 'PROFESSOR'}:
            return qs.filter(user=user)

        return qs.none()

    def perform_create(self, serializer):

        user = self.request.user

        if user.role not in {'STUDENT', 'PROFESSOR'}:
            raise PermissionDenied(
                'Solo Profesor y Estudiante pueden '
                'registrar su propia asistencia.'
            )

        lab = serializer.validated_data.get('lab')

        if not lab:
            raise ValidationError({
                'lab': 'Debe seleccionar un laboratorio.'
            })

        # Evita que el usuario tenga otra asistencia abierta.
        existing = Attendance.objects.filter(
            user=user,
            status=Attendance.Status.REGISTERED,
            exit_time__isnull=True
        ).exists()

        if existing:
            raise ValidationError({
                'user': 'Ya tienes una asistencia abierta.'
            })

        try:
            with transaction.atomic():

                serializer.save(
                    user=user,
                    created_by=user,
                    status=Attendance.Status.REGISTERED,
                    entry_time=timezone.now()
                )

        except IntegrityError:
            raise ValidationError({
                'user': 'Ya tienes una asistencia abierta.'
            })

    def update(self, request, *args, **kwargs):

        raise PermissionDenied(
            'Las asistencias no pueden modificarse directamente.'
        )

    def partial_update(self, request, *args, **kwargs):

        raise PermissionDenied(
            'Utiliza la acción de cierre para registrar tu salida.'
        )

    def destroy(self, request, *args, **kwargs):

        if request.user.role != 'ADMIN':
            raise PermissionDenied(
                'Solo el administrador puede eliminar asistencias.'
            )

        return super().destroy(request, *args, **kwargs)

    @action(detail=True, methods=['post'])
    def close(self, request, pk=None):

        attendance = self.get_object()
        user = request.user

        # Profesor y Estudiante solo cierran su propia asistencia.
        if user.role in {'STUDENT', 'PROFESSOR'}:

            if attendance.user_id != user.id:
                raise PermissionDenied(
                    'No puedes cerrar la asistencia de otro usuario.'
                )

        else:
            raise PermissionDenied(
                'Solo puedes cerrar tu propia asistencia.'
            )

        if attendance.exit_time:
            raise ValidationError(
                'La asistencia ya está cerrada.'
            )

        exit_time = timezone.now()

        if exit_time <= attendance.entry_time:
            raise ValidationError(
                'La salida debe ser posterior a la entrada.'
            )

        attendance.exit_time = exit_time
        attendance.status = Attendance.Status.CLOSED

        attendance.save(
            update_fields=['exit_time', 'status']
        )

        return Response(
            self.get_serializer(attendance).data,
            status=status.HTTP_200_OK
        )
