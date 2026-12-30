import csv
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from django.utils.crypto import get_random_string

from students import services
from students.models import Student


class Command(BaseCommand):
    help = (
        'Create login accounts for students that have none, and write the '
        'temporary passwords to a CSV file. Delete the file once distributed.'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--output',
            type=Path,
            help='CSV file to create (default: student_credentials_<timestamp>.csv).',
        )

    def handle(self, *args, **options):
        students = Student.objects.filter(user__isnull=True)
        if not students.exists():
            self.stdout.write(
                self.style.SUCCESS('All students already have login accounts.')
            )
            return

        path = options['output'] or Path(
            f'student_credentials_{timezone.now():%Y%m%d_%H%M%S}.csv'
        )

        # Accounts are only committed if their passwords reached the file.
        try:
            with (
                transaction.atomic(),
                path.open('x', newline='', encoding='utf-8') as csv_file,
            ):
                created = self.create_accounts(students, csv.writer(csv_file))
        except OSError as error:
            raise CommandError(f'Could not write {path}: {error}') from error

        self.stdout.write(self.style.SUCCESS(f'Created {created} student accounts.'))
        self.stdout.write(f'Credentials saved to: {path.resolve()}')

    def create_accounts(self, students, writer):
        user_model = get_user_model()
        created = 0
        writer.writerow(['Student Name', 'Roll Number', 'Username', 'Temporary Password'])

        for student in students:
            username = f'student_{student.roll_number}'
            if user_model.objects.filter(username__iexact=username).exists():
                self.stderr.write(
                    self.style.WARNING(
                        f'Skipped {student}: username {username} already exists.'
                    )
                )
                continue

            password = get_random_string(14)
            services.create_account(student, username, password)
            writer.writerow([student.name, student.roll_number, username, password])
            created += 1

        return created
