
from django.conf import settings
from django.core.mail import send_mail
from django.db.models import Q

from rest_framework import generics, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from apps.common.permissions import IsAdminRole

from .models import User
from .fcc_professors import PROFESSOR_NAMES
from .serializers import (
    AdminUserUpdateSerializer,
    ChangePasswordSerializer,
    CustomTokenObtainPairSerializer,
    ForgotPasswordSerializer,
    PasswordResetTokenSerializer,
    PasswordStrengthSerializer,
    ProfileUpdateSerializer,
    ProfessorOptionSerializer,
    ResetPasswordSerializer,
    UserCreateSerializer,
    UserSerializer,
)


# =========================================================
# REGISTRO
# =========================================================

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserCreateSerializer
    permission_classes = [permissions.AllowAny]

    def perform_create(self, serializer):
        # El serializer debe impedir el registro público como ADMIN.
        serializer.save()


# =========================================================
# AUTENTICACIÓN
# =========================================================

class LoginView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


class RefreshView(TokenRefreshView):
    permission_classes = [permissions.AllowAny]


# =========================================================
# PERFIL DEL USUARIO
# =========================================================

class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        serializer = ProfileUpdateSerializer(
            instance=request.user,
            data=request.data,
            partial=True
        )
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        return Response(UserSerializer(user).data)


# =========================================================
# CAMBIO DE CONTRASEÑA
# =========================================================

class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)

        user = request.user
        user.set_password(serializer.validated_data['new_password'])
        user.save(update_fields=['password'])

        return Response({
            'detail': 'La contraseña se actualizó correctamente.'
        }, status=status.HTTP_200_OK)


# =========================================================
# SEGURIDAD DE CONTRASEÑA
# =========================================================

class PasswordStrengthView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        user = (
            request.user
            if request.user.is_authenticated
            else None
        )

        serializer = PasswordStrengthSerializer(
            data=request.data,
            context={'user': user}
        )
        serializer.is_valid(raise_exception=True)

        return Response({
            'strength': serializer.validated_data['strength']
        })


# =========================================================
# RECUPERACIÓN DE CONTRASEÑA
# =========================================================

class ForgotPasswordView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data.get('user')

        response_data = {
            'detail': (
                'Si la cuenta existe, se envió un correo de recuperación.'
            )
        }

        if user:
            token_data = PasswordResetTokenSerializer.build_for_user(user)

            reset_link = request.build_absolute_uri(
                f"/reset-password?uid={token_data['uid']}"
                f"&token={token_data['token']}"
            )

            recipient = (
                user.alternate_email or user.institutional_email
            )

            if recipient:
                send_mail(
                    subject='Recuperación de contraseña - LabLogbook',
                    message=(
                        f"Hola {user.get_full_name() or user.username}.\n\n"
                        "Para recuperar su contraseña utiliza el siguiente "
                        f"enlace:\n{reset_link}\n\n"
                        "Si no solicitaste este cambio, ignora este mensaje."
                    ),
                    from_email=getattr(
                        settings,
                        'DEFAULT_FROM_EMAIL',
                        'noreply@lablogbook.local'
                    ),
                    recipient_list=[recipient],
                    fail_silently=True,
                )

            # Solo mostrar el token de prueba en desarrollo.
            if settings.DEBUG:
                response_data['debug_reset'] = token_data

        return Response(response_data, status=status.HTTP_200_OK)


class ResetPasswordView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data['user']
        user.set_password(serializer.validated_data['new_password'])
        user.save(update_fields=['password'])

        return Response({
            'detail': 'La contraseña se restableció correctamente.'
        }, status=status.HTTP_200_OK)


# =========================================================
# ADMINISTRACIÓN DE USUARIOS
# =========================================================

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by('id')
    serializer_class = UserSerializer

    def get_permissions(self):
        if self.action in {'list', 'retrieve', 'professors'}:
            return [permissions.IsAuthenticated()]

        return [IsAdminRole()]

    def get_queryset(self):
        user = self.request.user

        if not user.is_authenticated:
            return User.objects.none()

        visible_roles = [
            User.Role.STUDENT,
            User.Role.PROFESSOR,
            User.Role.SUPERVISOR,
        ]

        qs = User.objects.all().order_by(
            'first_name',
            'last_name',
            'username'
        )

        if user.role in {User.Role.ADMIN, User.Role.SUPERVISOR}:
            base_qs = qs.filter(role__in=visible_roles)
        else:
            return qs.none()

        search = (
            self.request.query_params.get('search') or ''
        ).strip()

        role = (
            self.request.query_params.get('role') or ''
        ).strip().upper()

        status_value = (
            self.request.query_params.get('status') or ''
        ).strip().upper()

        if search:
            base_qs = base_qs.filter(
                Q(first_name__icontains=search)
                | Q(last_name__icontains=search)
                | Q(username__icontains=search)
                | Q(student_code__icontains=search)
                | Q(institutional_email__icontains=search)
                | Q(alternate_email__icontains=search)
            )

        valid_roles = User.Role.values
        valid_statuses = User.Status.values

        if role in valid_roles:
            base_qs = base_qs.filter(role=role)

        if status_value in valid_statuses:
            base_qs = base_qs.filter(status=status_value)

        return base_qs

    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateSerializer

        if self.action in {'update', 'partial_update'}:
            return AdminUserUpdateSerializer

        return UserSerializer

    # -----------------------------------------------------
    # CATÁLOGO DE PROFESORES
    # -----------------------------------------------------

    @action(
        detail=False,
        methods=['get'],
        permission_classes=[permissions.IsAuthenticated]
    )
    def professors(self, request):
        registered_professors = User.objects.filter(
            role=User.Role.PROFESSOR,
            status=User.Status.ACTIVE,
            is_active=True
        ).order_by(
            'first_name',
            'last_name',
            'username'
        )

        options = []
        seen_names = set()

        for professor in registered_professors:
            full_name = (
                professor.get_full_name()
                or professor.first_name
                or professor.username
            ).strip()

            normalized = full_name.casefold()

            if normalized in seen_names:
                continue

            seen_names.add(normalized)

            options.append({
                'id': professor.id,
                'first_name': full_name,
                'last_name': '',
                'student_code': professor.student_code,
                'role': User.Role.PROFESSOR,
                'status': professor.status,
            })

        for index, name in enumerate(PROFESSOR_NAMES, start=1):
            full_name = name.strip()
            normalized = full_name.casefold()

            if not full_name or normalized in seen_names:
                continue

            seen_names.add(normalized)

            options.append({
                'id': f'directory-{index}',
                'first_name': full_name,
                'last_name': '',
                'student_code': '',
                'role': User.Role.PROFESSOR,
                'status': 'DIRECTORY',
            })

        options.sort(
            key=lambda item: item['first_name'].casefold()
        )

        return Response(options, status=status.HTTP_200_OK)

    # -----------------------------------------------------
    # ACTIVAR / DESACTIVAR USUARIOS
    # -----------------------------------------------------

    @action(detail=True, methods=['patch'])
    def toggle_status(self, request, pk=None):
        user = self.get_object()

        if user.role == User.Role.ADMIN:
            return Response(
                {'detail': 'No se puede modificar el estado de un administrador desde aquí.'},
                status=status.HTTP_403_FORBIDDEN
            )

        new_status = (
            User.Status.INACTIVE
            if user.status == User.Status.ACTIVE
            else User.Status.ACTIVE
        )

        user.status = new_status
        user.is_active = new_status == User.Status.ACTIVE

        user.save(update_fields=['status', 'is_active'])

        return Response(
            UserSerializer(user).data,
            status=status.HTTP_200_OK
        )
