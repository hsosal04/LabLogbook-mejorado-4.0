from django.core.management.base import BaseCommand, CommandError
from apps.accounts.models import User


class Command(BaseCommand):
    help = "Crea o actualiza la cuenta administradora principal de LabLogbook."

    def add_arguments(self, parser):
        parser.add_argument(
            "--username",
            default="202058364",
            help="Nombre de usuario del administrador."
        )
        parser.add_argument(
            "--password",
            required=True,
            help="Contraseña nueva para la cuenta administradora."
        )
        parser.add_argument(
            "--email",
            default="admin@lablogbook.edu",
            help="Correo electrónico del administrador."
        )
        parser.add_argument(
            "--enrollment",
            default="202058364",
            help="Matrícula del administrador."
        )

    def handle(self, *args, **options):
        username = options["username"].strip()
        password = options["password"]
        email = options["email"].strip()
        enrollment = options["enrollment"].strip()

        if not username or not password or not email:
            raise CommandError(
                "El usuario, la contraseña y el correo son obligatorios."
            )

        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                "email": email,
                "enrollment": enrollment or None,
                "first_name": "Administrador",
                "last_name": "LabLogbook",
                "role": User.Role.ADMIN,
                "is_active": True,
            },
        )

        user.email = email
        user.enrollment = enrollment or None
        user.first_name = "Administrador"
        user.last_name = "LabLogbook"
        user.role = User.Role.ADMIN
        user.is_active = True
        user.is_staff = True
        user.is_superuser = True
        user.set_password(password)

        user.save()

        if created:
            self.stdout.write(
                self.style.SUCCESS(
                    f"Cuenta administradora creada: {username}"
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    f"Cuenta administradora actualizada: {username}"
                )
            )
