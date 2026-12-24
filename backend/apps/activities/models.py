from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from apps.labs.models import Lab


class Activity(models.Model):

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pendiente'
        COMPLETED = 'COMPLETED', 'Completa'

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='created_activities'
    )

    lab = models.ForeignKey(
        Lab,
        on_delete=models.PROTECT,
        related_name='activities'
    )

    attendance = models.ForeignKey(
        'attendance.Attendance',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='activities'
    )

    activity_date = models.DateField()

    activity_time = models.TimeField()

    description = models.TextField()

    duration_minutes = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.PENDING
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-activity_date', '-created_at']

    def __str__(self):
        return (
            f'Actividad - {self.lab} - '
            f'{self.activity_date} - {self.status}'
        )


class ActivityHistory(models.Model):
    """
    Archivo histórico independiente de los registros antiguos.
    """

    original_id = models.PositiveIntegerField(
        primary_key=True
    )

    description = models.TextField(
        blank=True,
        default=''
    )

    status = models.CharField(max_length=20)

    original_created_at = models.DateTimeField(
        null=True,
        blank=True
    )

    original_updated_at = models.DateTimeField(
        null=True,
        blank=True
    )

    original_lab_id = models.PositiveIntegerField()

    activity_date = models.DateField(
        null=True,
        blank=True
    )

    class_time = models.CharField(
        max_length=30,
        blank=True,
        default=''
    )

    original_created_by_id = models.PositiveIntegerField()

    entry_time = models.DateTimeField(
        null=True,
        blank=True
    )

    exit_time = models.DateTimeField(
        null=True,
        blank=True
    )

    first_name = models.CharField(
        max_length=120,
        blank=True,
        default=''
    )

    last_name = models.CharField(
        max_length=120,
        blank=True,
        default=''
    )

    nrc = models.CharField(
        max_length=20,
        blank=True,
        default=''
    )

    resolved_at = models.DateTimeField(
        null=True,
        blank=True
    )

    original_resolved_by_id = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    student_code = models.CharField(
        max_length=50,
        blank=True,
        default=''
    )

    subject_name = models.CharField(
        max_length=160,
        blank=True,
        default=''
    )

    record_type = models.CharField(
        max_length=30,
        blank=True,
        default=''
    )

    archived_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['original_id']
        verbose_name = 'Actividad histórica'
        verbose_name_plural = 'Actividades históricas'

    def __str__(self):
        return f'Registro histórico #{self.original_id}'
