
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.accounts.models import User
from apps.labs.models import Lab


FCC_CLASSROOMS = [
    'CCO2 207',
    'CCO2 208',
    'CCO3 101',
    'CCO3 104',
    'CCO3 109',
    'CCO3 114',
    'CCO3 301',
    'CCO3 302',
    'CCO3 303',
    'CCO3 309',
    'CCO3 310',
    'CCO4 206',
    'CCO4 306',
    'CCO4 307',
    'CCO4 308',
    'CCO4 403',
    'CCO4 404',
]


def build_lab_payload(label):
    building, room = label.split()

    return {
        'code': f'{building}-{room}',
        'name': f'Salon {label}',
        'location': f'{building} - Aula {room}',
        'capacity': 35,
        'status': 'AVAILABLE',
    }


class Command(BaseCommand):
    help = 'Crea cuentas y salones de demostración para LabLogbook.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--password',
            required=True,
            help='Contraseña para las cuentas nuevas de demostración.'
        )

    @transaction.atomic
    def handle(self, *args, **options):
        password = options['password']

        if len(password) < 8:
            raise CommandError(
                'La contraseña debe tener al menos 8 caracteres.'
            )

        accounts = [
            {
                'username': '202058364',
                'email': 'admin@lablogbook.edu',
                'enrollment': '202058364',
                'first_name': 'Administrador',
                'last_name': 'LabLogbook',
                'role': User.Role.ADMIN,
                'is_staff': True,
                'is_superuser': True,
            },
            {
                'username': 'supervisor',
                'email': 'supervisor@example.com',
                'enrollment': 'SUP-001',
                'first_name': 'Lab',
                'last_name': 'Supervisor',
                'role': User.Role.SUPERVISOR,
                'is_staff': False,
                'is_superuser': False,
            },
            {
                'username': 'student',
                'email': 'student@example.com',
                'enrollment': 'STD-001',
                'first_name': 'Demo',
                'last_name': 'Student',
                'role': User.Role.STUDENT,
                'is_staff': False,
                'is_superuser': False,
            },
            {
                'username': 'professor',
                'email': 'professor@example.com',
                'enrollment': 'PROF-001',
                'first_name': 'Demo',
                'last_name': 'Profesor',
                'role': User.Role.PROFESSOR,
                'is_staff': False,
                'is_superuser': False,
            },
        ]

        for data in accounts:
            username = data['username']

            user = User.objects.filter(username=username).first()

            if user is None:
                user = User(**data)
                user.set_password(password)
                user.is_active = True
                user.save()

                self.stdout.write(
                    self.style.SUCCESS(
                        f'Cuenta creada: {username}'
                    )
                )
            else:
                user.role = data['role']
                user.is_active = True
                user.is_staff = data['is_staff']
                user.is_superuser = data['is_superuser']
                user.save(
                    update_fields=[
                        'role',
                        'is_active',
                        'is_staff',
                        'is_superuser',
                    ]
                )

                self.stdout.write(
                    self.style.WARNING(
                        f'Cuenta existente conservada: {username}'
                    )
                )

        supervisor = User.objects.get(username='supervisor')

        for label in FCC_CLASSROOMS:
            payload = build_lab_payload(label)

            lab, created = Lab.objects.update_or_create(
                code=payload['code'],
                defaults={
                    'name': payload['name'],
                    'location': payload['location'],
                    'capacity': payload['capacity'],
                    'status': payload['status'],
                }
            )

            lab.supervisors.add(supervisor)

            action = 'creado' if created else 'actualizado'

            self.stdout.write(
                f'Salón {action}: {payload["code"]}'
            )

        self.stdout.write(
            self.style.SUCCESS(
                'Datos básicos de demostración creados correctamente.'
            )
        )
