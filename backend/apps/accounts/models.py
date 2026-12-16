from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    class Role(models.TextChoices):
        ADMIN = 'ADMIN', 'Administrador'
        SUPERVISOR = 'SUPERVISOR', 'Supervisor'
        PROFESSOR = 'PROFESSOR', 'Profesor'
        STUDENT = 'STUDENT', 'Estudiante'

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.STUDENT
    )

    alternate_email = models.EmailField(
        blank=True,
        null=True
    )

    enrollment = models.CharField(
        max_length=30,
        unique=True,
        blank=True,
        null=True
    )

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.username} - {self.get_role_display()}'
