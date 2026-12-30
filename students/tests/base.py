from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings

from students.models import Course, Student

PASSWORD = 'correct-horse-battery'


@override_settings(
    # Keeps the suite independent of DEBUG in the local .env file.
    SECURE_SSL_REDIRECT=False,
    # The default hasher is slow on purpose, which only wastes time here.
    PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'],
)
class CampusTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        user_model = get_user_model()
        cls.physics = Course.objects.create(name='Physics')
        cls.maths = Course.objects.create(name='Mathematics')
        cls.staff = user_model.objects.create_user('boss', password=PASSWORD, is_staff=True)
        cls.user = user_model.objects.create_user(
            'asha', email='asha@example.com', password=PASSWORD
        )
        cls.student = Student.objects.create(
            user=cls.user,
            name='Asha Rao',
            roll_number='R1',
            email='asha@example.com',
            course=cls.physics,
        )

    def student_data(self, **overrides):
        return {
            'name': 'Ben Cole',
            'roll_number': 'R2',
            'email': 'ben@example.com',
            'course': self.maths.pk,
            'is_active': 'on',
            'username': 'ben',
            'password': PASSWORD,
        } | overrides
