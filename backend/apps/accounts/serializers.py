
from django.contrib.auth import password_validation
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ObjectDoesNotExist
from django.db import transaction
from django.db.models import Q
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode

from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User


# =========================================================
# UTILIDADES
# =========================================================

def find_user_by_identifier(identifier):
    """Busca una cuenta por usuario, matrícula o correo."""

    identifier = (identifier or "").strip()

    if not identifier:
        return None

    query = (
        Q(username__iexact=identifier)
        | Q(enrollment__iexact=identifier)
        | Q(email__iexact=identifier)
        | Q(alternate_email__iexact=identifier)
    )

    matches = User.objects.filter(query).distinct()

    if matches.count() != 1:
        return None

    return matches.first()


def get_user_email_queryset(value, exclude_pk=None):
    """Busca coincidencias en correos institucionales y alternativos."""

    queryset = User.objects.filter(
        Q(email__iexact=value)
        | Q(alternate_email__iexact=value)
    )

    if exclude_pk is not None:
        queryset = queryset.exclude(pk=exclude_pk)

    return queryset


# =========================================================
# USUARIO
# =========================================================

class UserSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "alternate_email",
            "enrollment",
            "role",
            "is_active",
        ]
        read_only_fields = fields


# =========================================================
# AUTENTICACIÓN
# =========================================================

class CustomTokenObtainPairSerializer(serializers.Serializer):

    username = serializers.CharField(
        required=False,
        allow_blank=True
    )

    identifier = serializers.CharField(
        required=False,
        allow_blank=True
    )

    password = serializers.CharField(
        write_only=True,
        trim_whitespace=False
    )

    @staticmethod
    def get_token(user):
        refresh = RefreshToken.for_user(user)

        refresh["role"] = user.role
        refresh["username"] = user.username
        refresh["full_name"] = user.get_full_name() or user.username
        refresh["email"] = user.email

        return refresh

    def validate(self, attrs):

        identifier = (
            attrs.get("identifier")
            or attrs.get("username")
            or ""
        ).strip()

        password = attrs.get("password") or ""

        if not identifier or not password:
            raise serializers.ValidationError({
                "detail": "Ingresa tu usuario y contraseña."
            })

        user = find_user_by_identifier(identifier)

        if user is None or not user.check_password(password):
            raise serializers.ValidationError({
                "detail": "Usuario o contraseña incorrectos."
            })

        if not user.is_active:
            raise serializers.ValidationError({
                "detail": "Tu cuenta está inactiva."
            })

        refresh = self.get_token(user)

        return {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
            "user": UserSerializer(user).data,
        }


# =========================================================
# REGISTRO DE USUARIOS - RF-01
# =========================================================

class RegisterSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        min_length=8,
        trim_whitespace=False
    )

    password_confirm = serializers.CharField(
        write_only=True,
        required=True,
        trim_whitespace=False
    )

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "alternate_email",
            "enrollment",
            "password",
            "password_confirm",
        ]
        read_only_fields = ["id"]

    def validate_username(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "El nombre de usuario es obligatorio."
            )

        queryset = User.objects.filter(
            username__iexact=value
        )

        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                "Este nombre de usuario ya está registrado."
            )

        return value

    def validate_first_name(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "El nombre es obligatorio."
            )

        return value

    def validate_last_name(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Los apellidos son obligatorios."
            )

        return value

    def validate_email(self, value):
        value = value.strip().lower()

        if not value:
            raise serializers.ValidationError(
                "El correo institucional es obligatorio."
            )

        if get_user_email_queryset(value).exists():
            raise serializers.ValidationError(
                "Este correo ya está registrado en otra cuenta."
            )

        return value

    def validate_alternate_email(self, value):
        if not value:
            return None

        value = value.strip().lower()

        if get_user_email_queryset(value).exists():
            raise serializers.ValidationError(
                "Este correo alternativo ya está registrado."
            )

        email = self.initial_data.get("email", "")
        email = (email or "").strip().lower()

        if email and value == email:
            raise serializers.ValidationError(
                "El correo alternativo debe ser diferente al institucional."
            )

        return value

    def validate_enrollment(self, value):
        value = (value or "").strip()

        if not value:
            raise serializers.ValidationError(
                "La matrícula es obligatoria."
            )

        queryset = User.objects.filter(
            enrollment__iexact=value
        )

        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                "Esta matrícula ya está registrada."
            )

        return value

    def validate_password(self, value):
        password_validation.validate_password(value)
        return value

    def validate(self, attrs):

        password = attrs.get("password")
        password_confirm = attrs.get("password_confirm")

        if password != password_confirm:
            raise serializers.ValidationError({
                "password_confirm": "Las contraseñas no coinciden."
            })

        email = attrs.get("email")
        alternate_email = attrs.get("alternate_email")

        if email and alternate_email:
            if email.lower() == alternate_email.lower():
                raise serializers.ValidationError({
                    "alternate_email":
                        "El correo alternativo debe ser diferente al institucional."
                })

        return attrs

    @transaction.atomic
    def create(self, validated_data):

        validated_data.pop("password_confirm", None)
        password = validated_data.pop("password")

        user = User(**validated_data)

        # El registro público nunca permite elegir privilegios.
        user.role = User.Role.STUDENT
        user.is_active = True

        user.set_password(password)
        user.save()

        return user


class UserCreateSerializer(RegisterSerializer):
    pass


# =========================================================
# PERFIL
# =========================================================

class ProfileSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "alternate_email",
            "enrollment",
            "role",
        ]
        read_only_fields = [
            "id",
            "username",
            "role",
            "enrollment",
        ]

    def validate_email(self, value):
        value = value.strip().lower()

        if not value:
            raise serializers.ValidationError(
                "El correo institucional es obligatorio."
            )

        if get_user_email_queryset(
            value,
            exclude_pk=self.instance.pk if self.instance else None
        ).exists():
            raise serializers.ValidationError(
                "Este correo ya pertenece a otro usuario."
            )

        alternate_email = self.initial_data.get("alternate_email")

        if alternate_email:
            alternate_email = alternate_email.strip().lower()

            if value == alternate_email:
                raise serializers.ValidationError(
                    "El correo debe ser diferente al alternativo."
                )

        elif self.instance and self.instance.alternate_email:
            if value == self.instance.alternate_email.lower():
                raise serializers.ValidationError(
                    "El correo debe ser diferente al alternativo."
                )

        return value

    def validate_alternate_email(self, value):
        if not value:
            return None

        value = value.strip().lower()

        if get_user_email_queryset(
            value,
            exclude_pk=self.instance.pk if self.instance else None
        ).exists():
            raise serializers.ValidationError(
                "Este correo alternativo ya pertenece a otro usuario."
            )

        email = self.initial_data.get("email")

        if email:
            email = email.strip().lower()
        elif self.instance:
            email = self.instance.email.lower()
        else:
            email = ""

        if email and value == email:
            raise serializers.ValidationError(
                "El correo alternativo debe ser diferente al institucional."
            )

        return value


class ProfileUpdateSerializer(ProfileSerializer):
    pass


# =========================================================
# CAMBIO DE CONTRASEÑA
# =========================================================

class ChangePasswordSerializer(serializers.Serializer):

    current_password = serializers.CharField(
        write_only=True
    )

    new_password = serializers.CharField(
        write_only=True,
        trim_whitespace=False
    )

    confirm_password = serializers.CharField(
        write_only=True,
        trim_whitespace=False
    )

    def validate(self, attrs):

        request = self.context.get("request")
        user = getattr(request, "user", None)

        if not user or not user.is_authenticated:
            raise serializers.ValidationError({
                "detail": "Debes iniciar sesión."
            })

        if not user.check_password(attrs["current_password"]):
            raise serializers.ValidationError({
                "current_password": "La contraseña actual es incorrecta."
            })

        if attrs["new_password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({
                "confirm_password": "Las contraseñas no coinciden."
            })

        if user.check_password(attrs["new_password"]):
            raise serializers.ValidationError({
                "new_password": "La nueva contraseña debe ser diferente."
            })

        password_validation.validate_password(
            attrs["new_password"],
            user=user
        )

        return attrs


# =========================================================
# SEGURIDAD DE CONTRASEÑA
# =========================================================

class PasswordStrengthSerializer(serializers.Serializer):

    password = serializers.CharField(
        write_only=True,
        trim_whitespace=False
    )

    def validate(self, attrs):

        password = attrs["password"]
        score = 0

        if len(password) >= 8:
            score += 1

        if len(password) >= 12:
            score += 1

        if any(char.islower() for char in password):
            score += 1

        if any(char.isupper() for char in password):
            score += 1

        if any(char.isdigit() for char in password):
            score += 1

        if any(not char.isalnum() for char in password):
            score += 1

        if score <= 2:
            strength = "DEBIL"
        elif score <= 4:
            strength = "MEDIA"
        else:
            strength = "ALTA"

        attrs["strength"] = strength

        return attrs


# =========================================================
# RECUPERACIÓN DE CONTRASEÑA
# =========================================================

class ForgotPasswordSerializer(serializers.Serializer):

    identifier = serializers.CharField(
        required=True,
        allow_blank=False
    )

    def validate(self, attrs):

        user = find_user_by_identifier(
            attrs["identifier"]
        )

        if user and not user.is_active:
            user = None

        attrs["user"] = user

        return attrs


class PasswordResetTokenSerializer(serializers.Serializer):

    uid = serializers.CharField()
    token = serializers.CharField()

    @staticmethod
    def build_for_user(user):
        return {
            "uid": urlsafe_base64_encode(
                force_bytes(user.pk)
            ),
            "token": default_token_generator.make_token(user),
        }

    def validate(self, attrs):

        try:
            decoded_uid = urlsafe_base64_decode(
                attrs["uid"]
            ).decode()

            user = User.objects.get(pk=decoded_uid)

        except (
            ValueError,
            TypeError,
            OverflowError,
            ObjectDoesNotExist,
        ):
            raise serializers.ValidationError({
                "detail": "El enlace de recuperación no es válido."
            })

        if not user.is_active:
            raise serializers.ValidationError({
                "detail": "La cuenta está inactiva."
            })

        if not default_token_generator.check_token(
            user,
            attrs["token"]
        ):
            raise serializers.ValidationError({
                "detail": "El enlace expiró o ya fue utilizado."
            })

        attrs["user"] = user

        return attrs


class ResetPasswordSerializer(serializers.Serializer):

    uid = serializers.CharField()
    token = serializers.CharField()

    new_password = serializers.CharField(
        write_only=True,
        trim_whitespace=False
    )

    confirm_password = serializers.CharField(
        write_only=True,
        trim_whitespace=False
    )

    def validate(self, attrs):

        if attrs["new_password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({
                "confirm_password": "Las contraseñas no coinciden."
            })

        token_serializer = PasswordResetTokenSerializer(
            data={
                "uid": attrs["uid"],
                "token": attrs["token"],
            }
        )

        token_serializer.is_valid(
            raise_exception=True
        )

        user = token_serializer.validated_data["user"]

        password_validation.validate_password(
            attrs["new_password"],
            user=user
        )

        attrs["user"] = user

        return attrs


# =========================================================
# ADMINISTRACIÓN DE USUARIOS
# =========================================================

class UserAdminSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "alternate_email",
            "enrollment",
            "role",
            "is_active",
        ]
        read_only_fields = ["id"]

    def validate_username(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "El nombre de usuario es obligatorio."
            )

        queryset = User.objects.filter(
            username__iexact=value
        )

        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                "Este nombre de usuario ya está registrado."
            )

        return value

    def validate_email(self, value):
        value = value.strip().lower()

        if not value:
            raise serializers.ValidationError(
                "El correo institucional es obligatorio."
            )

        if get_user_email_queryset(
            value,
            exclude_pk=self.instance.pk if self.instance else None
        ).exists():
            raise serializers.ValidationError(
                "Este correo ya está registrado."
            )

        alternate_email = self.initial_data.get("alternate_email")

        if alternate_email:
            if value == alternate_email.strip().lower():
                raise serializers.ValidationError(
                    "El correo debe ser diferente al alternativo."
                )

        elif self.instance and self.instance.alternate_email:
            if value == self.instance.alternate_email.lower():
                raise serializers.ValidationError(
                    "El correo debe ser diferente al alternativo."
                )

        return value

    def validate_alternate_email(self, value):
        if not value:
            return None

        value = value.strip().lower()

        if get_user_email_queryset(
            value,
            exclude_pk=self.instance.pk if self.instance else None
        ).exists():
            raise serializers.ValidationError(
                "Este correo alternativo ya está registrado."
            )

        email = self.initial_data.get("email")

        if email:
            email = email.strip().lower()
        elif self.instance:
            email = self.instance.email.lower()
        else:
            email = ""

        if email and value == email:
            raise serializers.ValidationError(
                "El correo alternativo debe ser diferente al institucional."
            )

        return value

    def validate_enrollment(self, value):
        if not value:
            return value

        value = value.strip()

        queryset = User.objects.filter(
            enrollment__iexact=value
        )

        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                "Esta matrícula ya está registrada."
            )

        return value

    def validate_role(self, value):
        if value not in User.Role.values:
            raise serializers.ValidationError(
                "El rol seleccionado no es válido."
            )

        return value


class AdminUserUpdateSerializer(UserAdminSerializer):
    pass


class RoleUpdateSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = ["role"]

    def validate_role(self, value):
        if value not in User.Role.values:
            raise serializers.ValidationError(
                "El rol seleccionado no es válido."
            )

        return value


class ProfessorOptionSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = [
            "id",
            "first_name",
            "last_name",
            "enrollment",
            "role",
            "is_active",
        ]
