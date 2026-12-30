from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase


class CourseMigrationTests(TransactionTestCase):
    before = [('students', '0004_student_user')]
    after = [('students', '0007_finalize_course')]

    def migrate(self, target):
        executor = MigrationExecutor(connection)
        executor.migrate(target)
        return MigrationExecutor(connection).loader.project_state(target).apps

    def test_text_courses_become_records_and_back(self):
        self.addCleanup(self.migrate, self.after)
        Student = self.migrate(self.before).get_model('students', 'Student')
        for number, course in enumerate(['Physics', ' physics ', 'Maths']):
            Student.objects.create(
                name='S', roll_number=str(number), email=f'{number}@x.com', course=course
            )

        apps = self.migrate(self.after)
        Student = apps.get_model('students', 'Student')
        self.assertEqual(apps.get_model('students', 'Course').objects.count(), 2)
        self.assertEqual(
            list(Student.objects.order_by('roll_number').values_list('course__name', flat=True)),
            ['Physics', 'Physics', 'Maths'],
        )

        Student = self.migrate(self.before).get_model('students', 'Student')
        self.assertEqual(Student.objects.get(roll_number='1').course, 'Physics')
