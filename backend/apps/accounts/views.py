import logging

from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from rest_framework import generics, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from .models import User
from .serializers import (
    RegisterSerializer,
    UserSerializer,
    CustomTokenObtainPairSerializer,
    ProfileSerializer,
    ProfileUpdateSerializer,
    ChangePasswordSerializer,
    PasswordStrengthSerializer,
    ForgotPasswordSerializer,
    PasswordResetTokenSerializer,
    ResetPasswordSerializer,
    UserAdminSerializer,
    AdminUserUpdateSerializer,
    RoleUpdateSerializer,
)

logger = logging.getLogger(__name__)


# =========================================================
# PERMISOS
# =========================================================

class IsAdminRole(permissions.BasePermission):
    """Permite el acceso únicamente a administradores."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == User.Role.ADMIN
        )


class IsAdminOrSupervisor(permissions.BasePermission):
    """Permite el acceso a administradores y supervisores."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role in [
                User.Role.ADMIN,
                User.Role.SUPERVISOR,
            ]
        )


# =========================================================
# REGISTRO
# =========================================================

class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


# =========================================================
# INICIO DE SESIÓN
# =========================================================

class LoginView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer
    permission_classes = [permissions.AllowAny]


class RefreshView(TokenRefreshView):
    permission_classes = [permissions.AllowAny]


# =========================================================
# PERFIL DEL USUARIO
# =========================================================

class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        serializer = ProfileSerializer(request.user)
        return Response(serializer.data)

    def patch(self, request):
        serializer = ProfileUpdateSerializer(
            request.user,
            data=request.data,
            partial=True,
            context={"request": request},
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(ProfileSerializer(request.user).data)

    def put(self, request):
        serializer = ProfileUpdateSerializer(
            request.user,
            data=request.data,
            context={"request": request},
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(ProfileSerializer(request.user).data)


# =========================================================
# CAMBIO DE CONTRASEÑA
# =========================================================

class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={"request": request},
        )

        serializer.is_valid(raise_exception=True)

        request.user.set_password(
            serializer.validated_data["new_password"]
        )
        request.user.save(update_fields=["password"])

        return Response(
            {"detail": "La contraseña se actualizó correctamente."},
            status=status.HTTP_200_OK,
        )


# =========================================================
# SEGURIDAD DE CONTRASEÑA
# =========================================================

class PasswordStrengthView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordStrengthSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        return Response({
            "strength": serializer.validated_data["strength"]
        })


# =========================================================
# RECUPERACIÓN DE CONTRASEÑA
# =========================================================

class ForgotPasswordView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data.get("user")

        # No revelamos si la cuenta existe o no.
        if user:
            recipient = user.alternate_email or user.email

            if recipient:
                uid = urlsafe_base64_encode(force_bytes(user.pk))
                token = default_token_generator.make_token(user)

                frontend_url = getattr(
                    settings,
                    "PASSWORD_RESET_FRONTEND_URL",
                    "http://localhost:4200/reset-password",
                )

                reset_url = (
                    f"{frontend_url}?uid={uid}&token={token}"
                )

                try:
                    send_mail(
                        subject="Recuperación de contraseña - LabLogbook",
                        message=(
                            f"Hola {user.first_name or user.username},\n\n"
                            "Recibimos una solicitud para restablecer "
                            "tu contraseña.\n\n"
                            f"Utiliza el siguiente enlace:\n{reset_url}\n\n"
                            "Si no solicitaste este cambio, ignora "
                            "este mensaje."
                        ),
                        from_email=getattr(
                            settings,
                            "DEFAULT_FROM_EMAIL",
                            None,
                        ),
                        recipient_list=[recipient],
                        fail_silently=False,
                    )
                except Exception:
                    logger.exception(
                        "No se pudo enviar el correo de recuperación."
                    )

        return Response({
            "detail": (
                "Si la cuenta existe, recibirás instrucciones "
                "para recuperar tu contraseña."
            )
        })


class ResetPasswordView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data["user"]
        user.set_password(
            serializer.validated_data["new_password"]
        )
        user.save(update_fields=["password"])

        return Response({
            "detail": "La contraseña se restableció correctamente."
        })


# =========================================================
# ADMINISTRACIÓN DE USUARIOS
# =========================================================

class UserAdminViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by("id")
    serializer_class = UserAdminSerializer
    permission_classes = [IsAdminRole]

    def get_serializer_class(self):
        if self.action in ["update", "partial_update"]:
            return AdminUserUpdateSerializer

        if self.action == "change_role":
            return RoleUpdateSerializer

        return UserAdminSerializer

    def perform_create(self, serializer):
        # Las cuentas creadas desde el panel administrativo
        # reciben una contraseña inutilizable hasta que se establezca otra.
        user = serializer.save()
        user.set_unusable_password()
        user.save(update_fields=["password"])

    def destroy(self, request, *args, **kwargs):
        user = self.get_object()

        if user.pk == request.user.pk:
            return Response(
                {"detail": "No puedes eliminar tu propia cuenta."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if (
            user.role == User.Role.ADMIN
            and User.objects.filter(
                role=User.Role.ADMIN,
                is_active=True,
            ).count() <= 1
        ):
            return Response(
                {"detail": "No puedes eliminar al último administrador activo."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return super().destroy(request, *args, **kwargs)

    @action(
        detail=True,
        methods=["patch"],
        url_path="change-role",
    )
    def change_role(self, request, pk=None):
        user = self.get_object()

        serializer = RoleUpdateSerializer(
            user,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)

        if (
            user.role == User.Role.ADMIN
            and serializer.validated_data["role"] != User.Role.ADMIN
            and User.objects.filter(
                role=User.Role.ADMIN,
                is_active=True,
            ).count() <= 1
        ):
            return Response(
                {"detail": "No puedes cambiar el rol del último administrador activo."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer.save()

        return Response(UserAdminSerializer(user).data)


# Compatibilidad con user_urls.py
UserViewSet = UserAdminViewSet
