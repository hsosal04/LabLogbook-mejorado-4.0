
from django.contrib.auth import password_validation
from django.contrib.auth.tokens import default_token_generator
from django.db.models import Q
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode

from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User


# =========================================================
# UTILIDADES
# =========================================================

def get_user_model_fields():
    """Obtiene los campos concretos disponibles en User."""
    return {
        field.name
        for field in User._meta.concrete_fields
    }


def find_user_by_identifier(identifier):
    """Busca una cuenta por usuario, matrícula o correo."""
    identifier = (identifier or '').strip()

    if not identifier:
        return None

    available_fields = get_user_model_fields()

    lookup_fields = [
        'username',
        'student_code',
        'institutional_email',
        'alternate_email',
        'email',
    ]

    query = Q()

    for field in lookup_fields:
        if field in available_fields:
            query |= Q(**{f'{field}__iexact': identifier})

    if not query:
        return None

    matches = User.objects.filter(query).distinct()

    if matches.count() != 1:
        return None

    return matches.first()


# =========================================================
# USUARIO
# =========================================================

class UserSerializer(serializers.ModelSerializer):
    """Datos del usuario que se devuelven al frontend."""

    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'first_name',
            'last_name',
            'email',
            'student_code',
            'institutional_email',
            'alternate_email',
            'department',
            'phone',
            'photo_url',
            'role',
            'is_active',
            'status',
        ]
        read_only_fields = fields


# =========================================================
# AUTENTICACIÓN
# =========================================================

class CustomTokenObtainPairSerializer(serializers.Serializer):
    """Inicio de sesión con usuario, matrícula o correo."""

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
        required=True,
        trim_whitespace=False
    )

    @staticmethod
    def get_token(user):
        refresh = RefreshToken.for_user(user)

        refresh['role'] = user.role
        refresh['username'] = user.username
        refresh['full_name'] = (
            user.get_full_name() or user.username
        )
        refresh['institutional_email'] = user.institutional_email

        return refresh

    def validate(self, attrs):
        identifier = (
            attrs.get('identifier')
            or attrs.get('username')
            or ''
        ).strip()

        password = attrs.get('password') or ''

        if not identifier or not password:
            raise serializers.ValidationError({
                'detail': 'Ingresa tu usuario y contraseña.'
            })

        user = find_user_by_identifier(identifier)

        if user is None:
            raise serializers.ValidationError({
                'detail': 'Usuario, matrícula o correo no válido.'
            })

        if not user.check_password(password):
            raise serializers.ValidationError({
                'detail': 'La contraseña es incorrecta.'
            })

        if not user.is_active or user.status != User.Status.ACTIVE:
            raise serializers.ValidationError({
                'detail': 'Tu cuenta está inactiva.'
            })

        refresh = self.get_token(user)

        return {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user': UserSerializer(user).data,
        }


# =========================================================
# REGISTRO
# =========================================================

class UserCreateSerializer(serializers.ModelSerializer):
    """Registro de usuarios y creación de cuentas operativas."""

    password = serializers.CharField(
        write_only=True,
        required=True,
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
            'username',
            'first_name',
            'last_name',
            'email',
            'student_code',
            'institutional_email',
            'alternate_email',
            'department',
            'phone',
            'role',
            'password',
            'password_confirm',
        ]

    def validate_role(self, value):
        allowed_roles = [
            User.Role.STUDENT,
            User.Role.PROFESSOR,
            User.Role.SUPERVISOR,
        ]

        if value not in allowed_roles:
            raise serializers.ValidationError(
                'No está permitido registrar este rol.'
            )

        return value

    def validate(self, attrs):
        password = attrs.get('password')
        password_confirm = attrs.get('password_confirm')

        if password != password_confirm:
            raise serializers.ValidationError({
                'password_confirm': 'Las contraseñas no coinciden.'
            })

        password_validation.validate_password(password)

        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')

        # El registro público nunca debe crear administradores.
        role = validated_data.get('role', User.Role.STUDENT)

        if role == User.Role.ADMIN:
            raise serializers.ValidationError({
                'role': 'No está permitido crear administradores.'
            })

        user = User(**validated_data)
        user.set_password(password)
        user.status = User.Status.ACTIVE
        user.is_active = True
        user.save()

        return user


# Compatibilidad con código que todavía utilice RegisterSerializer.
class RegisterSerializer(UserCreateSerializer):
    pass


# =========================================================
# CAMBIO DE CONTRASEÑA
# =========================================================

class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(
        write_only=True,
        required=True
    )

    new_password = serializers.CharField(
        write_only=True,
        required=True,
        trim_whitespace=False
    )

    confirm_password = serializers.CharField(
        write_only=True,
        required=True,
        trim_whitespace=False
    )

    def validate(self, attrs):
        request = self.context.get('request')
        user = getattr(request, 'user', None)

        if not user or not user.is_authenticated:
            raise serializers.ValidationError({
                'detail': 'Debes iniciar sesión.'
            })

        if not user.check_password(attrs['current_password']):
            raise serializers.ValidationError({
                'current_password': 'La contraseña actual es incorrecta.'
            })

        if attrs['new_password'] != attrs['confirm_password']:
            raise serializers.ValidationError({
                'confirm_password': 'Las contraseñas no coinciden.'
            })

        if user.check_password(attrs['new_password']):
            raise serializers.ValidationError({
                'new_password': (
                    'La nueva contraseña debe ser diferente '
                    'a la contraseña actual.'
                )
            })

        password_validation.validate_password(
            attrs['new_password'],
            user=user
        )

        return attrs


# =========================================================
# SEGURIDAD DE CONTRASEÑA
# =========================================================

class PasswordStrengthSerializer(serializers.Serializer):
    password = serializers.CharField(
        write_only=True,
        required=True,
        trim_whitespace=False
    )

    def validate(self, attrs):
        password = attrs['password']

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
            strength = 'DEBIL'
        elif score <= 4:
            strength = 'MEDIA'
        else:
            strength = 'ALTA'

        attrs['strength'] = strength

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
        identifier = attrs['identifier'].strip()

        user = find_user_by_identifier(identifier)

        if user and (
            not user.is_active
            or user.status != User.Status.ACTIVE
        ):
            user = None

        attrs['user'] = user

        return attrs


class PasswordResetTokenSerializer(serializers.Serializer):
    uid = serializers.CharField(required=True)
    token = serializers.CharField(required=True)

    @staticmethod
    def build_for_user(user):
        return {
            'uid': urlsafe_base64_encode(
                force_bytes(user.pk)
            ),
            'token': default_token_generator.make_token(user),
        }

    def validate(self, attrs):
        try:
            decoded_uid = urlsafe_base64_decode(
                attrs['uid']
            ).decode()

            user = User.objects.get(pk=decoded_uid)

        except (
            ValueError,
            TypeError,
            OverflowError,
            User.DoesNotExist,
        ):
            raise serializers.ValidationError({
                'detail': 'El enlace de recuperación no es válido.'
            })

        if not user.is_active or user.status != User.Status.ACTIVE:
            raise serializers.ValidationError({
                'detail': 'La cuenta está inactiva.'
            })

        if not default_token_generator.check_token(
            user,
            attrs['token']
        ):
            raise serializers.ValidationError({
                'detail': 'El enlace expiró o ya fue utilizado.'
            })

        attrs['user'] = user

        return attrs


class ResetPasswordSerializer(serializers.Serializer):
    uid = serializers.CharField(required=True)
    token = serializers.CharField(required=True)

    new_password = serializers.CharField(
        write_only=True,
        required=True,
        trim_whitespace=False
    )

    confirm_password = serializers.CharField(
        write_only=True,
        required=True,
        trim_whitespace=False
    )

    def validate(self, attrs):
        if attrs['new_password'] != attrs['confirm_password']:
            raise serializers.ValidationError({
                'confirm_password': 'Las contraseñas no coinciden.'
            })

        # Reutilizamos la validación del token.
        token_serializer = PasswordResetTokenSerializer(
            data={
                'uid': attrs['uid'],
                'token': attrs['token'],
            }
        )

        token_serializer.is_valid(raise_exception=True)

        user = token_serializer.validated_data['user']

        password_validation.validate_password(
            attrs['new_password'],
            user=user
        )

        attrs['user'] = user

        return attrs


# =========================================================
# ACTUALIZACIÓN DE PERFIL
# =========================================================

class ProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'first_name',
            'last_name',
            'email',
            'alternate_email',
            'department',
            'phone',
            'photo_url',
        ]


# =========================================================
# OPCIONES DE PROFESORES
# =========================================================

class ProfessorOptionSerializer(serializers.Serializer):
    id = serializers.CharField()
    first_name = serializers.CharField()
    last_name = serializers.CharField(allow_blank=True)
    student_code = serializers.CharField(allow_blank=True)
    role = serializers.CharField()
    status = serializers.CharField()


# =========================================================
# ACTUALIZACIÓN DE ROL
# =========================================================

class RoleUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['role']


# =========================================================
# ADMINISTRACIÓN DE USUARIOS
# =========================================================

class AdminUserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'first_name',
            'last_name',
            'email',
            'student_code',
            'institutional_email',
            'alternate_email',
            'department',
            'phone',
            'role',
            'is_active',
            'status',
        ]

    def validate_role(self, value):
        if value not in User.Role.values:
            raise serializers.ValidationError(
                'El rol seleccionado no es válido.'
            )

        return value

    def validate(self, attrs):
        status_value = attrs.get('status')
        is_active = attrs.get('is_active')

        if status_value == User.Status.ACTIVE:
            attrs['is_active'] = True
        elif status_value == User.Status.INACTIVE:
            attrs['is_active'] = False
        elif is_active is not None:
            attrs['status'] = (
                User.Status.ACTIVE
                if is_active
                else User.Status.INACTIVE
            )

        return attrs
