from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils import timezone


class Attendance(models.Model):

    class Status(models.TextChoices):
        REGISTERED = 'REGISTERED', 'Registrada'
        CLOSED = 'CLOSED', 'Cerrada'
        CANCELLED = 'CANCELLED', 'Cancelada'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='attendances'
    )

    lab = models.ForeignKey(
        'labs.Lab',
        on_delete=models.PROTECT,
        related_name='attendances'
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_attendances'
    )

    entry_time = models.DateTimeField(default=timezone.now)

    exit_time = models.DateTimeField(
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.REGISTERED
    )

    class Meta:
        ordering = ['-entry_time']

        constraints = [
            models.UniqueConstraint(
                fields=['user'],
                condition=Q(
                    status='REGISTERED',
                    exit_time__isnull=True
                ),
                name='uniq_open_attendance_per_user'
            )
        ]

    def clean(self):
        if self.exit_time and self.exit_time <= self.entry_time:
            from django.core.exceptions import ValidationError
            raise ValidationError(
                'La salida debe ser posterior a la entrada.'
            )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return (
            f'{self.user} - {self.lab} - '
            f'{self.entry_time}'
        )
