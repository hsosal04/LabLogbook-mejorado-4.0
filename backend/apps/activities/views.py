from rest_framework import permissions, viewsets
from rest_framework.exceptions import PermissionDenied

from .models import Activity
from .serializers import ActivitySerializer


class ActivityViewSet(viewsets.ModelViewSet):

    serializer_class = ActivitySerializer

    permission_classes = [permissions.IsAuthenticated]

    queryset = Activity.objects.select_related(
        'lab',
        'created_by',
        'attendance',
        'attendance__user',
        'attendance__lab',
    ).all()

    def get_queryset(self):
        user = self.request.user

        if not user.is_authenticated:
            return Activity.objects.none()

        qs = self.queryset.order_by(
            '-activity_date',
            '-created_at'
        )

        # El Administrador puede consultar todas las actividades.
        if user.role == 'ADMIN':
            return qs

        # El Supervisor solo consulta actividades
        # de los laboratorios que tiene asignados.
        if user.role == 'SUPERVISOR':
            return qs.filter(
                lab__supervisors=user
            ).distinct()

        # Profesor y Estudiante no acceden a este módulo.
        return Activity.objects.none()

    def perform_create(self, serializer):
        user = self.request.user

        if user.role not in {'ADMIN', 'SUPERVISOR'}:
            raise PermissionDenied(
                'No tienes permisos para registrar actividades.'
            )

        serializer.save(
            created_by=user
        )

    def perform_update(self, serializer):
        user = self.request.user

        if user.role not in {'ADMIN', 'SUPERVISOR'}:
            raise PermissionDenied(
                'No tienes permisos para modificar actividades.'
            )

        instance = self.get_object()

        # El Supervisor solo puede modificar actividades
        # de laboratorios que tiene asignados.
        if user.role == 'SUPERVISOR':
            if not instance.lab.supervisors.filter(
                pk=user.pk
            ).exists():
                raise PermissionDenied(
                    'No puedes modificar actividades de '
                    'laboratorios que no tienes asignados.'
                )

        # Se conserva el creador original de la actividad.
        serializer.save()

    def perform_destroy(self, instance):
        user = self.request.user

        if user.role != 'ADMIN':
            raise PermissionDenied(
                'Solo el administrador puede eliminar actividades.'
            )

        instance.delete()
