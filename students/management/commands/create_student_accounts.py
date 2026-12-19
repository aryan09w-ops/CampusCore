
import csv
from pathlib import Path
from datetime import datetime

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils.crypto import get_random_string

from students.models import Student


User = get_user_model()


class Command(BaseCommand):

    help = 'Create login accounts for existing students'

    def handle(self, *args, **options):

        # Find students who do not have login accounts
        students = Student.objects.filter(user__isnull=True)

        if not students.exists():
            self.stdout.write(
                self.style.SUCCESS(
                    'All students already have login accounts.'
                )
            )
            return

        # Prepare the credentials file
        filename = f'student_credentials_{datetime.now():%Y%m%d_%H%M%S}.csv'
        file_path = Path.cwd() / filename

        created_count = 0

        with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:

            writer = csv.writer(csvfile)

            writer.writerow([
                'Student Name',
                'Roll Number',
                'Username',
                'Temporary Password'
            ])

            for student in students:

                # Generate a username from the roll number
                username = f'student_{student.roll_number}'

                # Avoid duplicate usernames
                if User.objects.filter(username=username).exists():
                    self.stdout.write(
                        self.style.WARNING(
                            f'Skipped {student.name}: username {username} already exists.'
                        )
                    )
                    continue

                # Generate a temporary password
                password = get_random_string(14)

                # Create the login account
                user = User.objects.create_user(
                    username=username,
                    password=password,
                    email=student.email
                )

                # Link the account to the student record
                student.user = user
                student.save(update_fields=['user'])

                # Save credentials to CSV
                writer.writerow([
                    student.name,
                    student.roll_number,
                    username,
                    password
                ])

                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created {created_count} student accounts.'
            )
        )

        self.stdout.write(
            f'Credentials saved to: {file_path}'
        )
