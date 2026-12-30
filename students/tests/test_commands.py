import csv
import tempfile
from io import StringIO
from pathlib import Path

from django.core.management import CommandError, call_command
from django.contrib.auth import authenticate

from students.models import Student

from .base import CampusTestCase


class CreateStudentAccountsTests(CampusTestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'out.csv'

    def run_command(self):
        out = StringIO()
        call_command('create_student_accounts', output=self.path, stdout=out, stderr=out)
        return out.getvalue()

    def add_student(self):
        return Student.objects.create(
            name='Ben', roll_number='R2', email='ben@example.com', course=self.maths
        )

    def test_exported_credentials_work(self):
        student = self.add_student()
        self.run_command()
        with self.path.open(encoding='utf-8', newline='') as csv_file:
            [row] = csv.DictReader(csv_file)
        user = authenticate(
            username=row['Username'], password=row['Temporary Password']
        )
        student.refresh_from_db()
        self.assertEqual(user, student.user)

    def test_no_file_when_nothing_to_do(self):
        self.assertIn('already have login accounts', self.run_command())
        self.assertFalse(self.path.exists())

    def test_existing_file_is_not_overwritten(self):
        self.path.write_text('keep me')
        student = self.add_student()
        with self.assertRaises(CommandError):
            self.run_command()
        self.assertEqual(self.path.read_text(), 'keep me')
        student.refresh_from_db()
        self.assertIsNone(student.user)
