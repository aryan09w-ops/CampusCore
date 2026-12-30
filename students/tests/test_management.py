from django.contrib.auth import get_user_model
from django.urls import reverse

from students.models import Course, Student

from .base import CampusTestCase

User = get_user_model()


class StudentManagementTests(CampusTestCase):
    def setUp(self):
        self.client.force_login(self.staff)

    def add(self, **overrides):
        return self.client.post(
            reverse('students:student_add'), self.student_data(**overrides)
        )

    def test_add_creates_record_and_login(self):
        response = self.add()
        student = Student.objects.get(roll_number='R2')
        self.assertRedirects(response, student.get_absolute_url())
        self.assertEqual(student.user.username, 'ben')
        self.assertEqual(student.user.email, 'ben@example.com')
        self.assertFalse(student.user.is_staff)

    def test_add_rejects_bad_input_without_creating_anything(self):
        cases = {
            'password': '12345678',
            'username': 'ASHA',
            'email': 'ASHA@example.com',
            'roll_number': 'R1',
        }
        for field, value in cases.items():
            with self.subTest(field=field):
                response = self.add(**{field: value})
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.context['form'].errors)
                self.assertEqual(Student.objects.count(), 1)
                self.assertEqual(User.objects.count(), 2)

    def test_edit_updates_login_email(self):
        self.client.post(
            reverse('students:student_edit', args=[self.student.pk]),
            self.student_data(roll_number='R1', email='new@example.com'),
        )
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, 'new@example.com')

    def test_delete_requires_post_and_removes_login(self):
        url = reverse('students:student_delete', args=[self.student.pk])
        self.client.get(url)
        self.assertTrue(Student.objects.exists())
        self.client.post(url)
        self.assertFalse(Student.objects.exists())
        self.assertFalse(User.objects.filter(pk=self.user.pk).exists())

    def test_delete_keeps_staff_login(self):
        self.student.user = self.staff
        self.student.save()
        self.client.post(reverse('students:student_delete', args=[self.student.pk]))
        self.assertFalse(Student.objects.exists())
        self.assertTrue(User.objects.filter(pk=self.staff.pk).exists())


class DirectoryTests(CampusTestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        for number in range(12):
            Student.objects.create(
                name=f'Pupil {number:02}',
                roll_number=f'P{number}',
                email=f'p{number}@example.com',
                course=cls.maths,
                is_active=number % 2 == 0,
            )

    def setUp(self):
        self.client.force_login(self.staff)

    def list(self, **params):
        return self.client.get(reverse('students:student_list'), params)

    def count(self, **params):
        return self.list(**params).context['page_obj'].paginator.count

    def test_filters(self):
        self.assertEqual(self.count(), 13)
        self.assertEqual(self.count(q='asha'), 1)
        self.assertEqual(self.count(q='mathem'), 12)
        self.assertEqual(self.count(course=self.maths.pk, status='inactive'), 6)
        self.assertEqual(self.count(course='junk', status='junk'), 13)

    def test_page_links_keep_filters(self):
        response = self.list(q='pupil')
        self.assertContains(response, '?q=pupil&amp;page=2')

    def test_query_count_does_not_grow_with_rows(self):
        # session, user, count, page, course dropdown
        with self.assertNumQueries(5):
            self.list()

    def test_dashboard_totals(self):
        context = self.client.get(reverse('students:dashboard')).context
        self.assertEqual(context['stats'], {'total': 13, 'active': 7, 'inactive': 6})
        self.assertEqual(
            [(c.name, c.student_count) for c in context['courses']],
            [('Mathematics', 12), ('Physics', 1)],
        )


class CourseTests(CampusTestCase):
    def setUp(self):
        self.client.force_login(self.staff)

    def test_duplicate_name_is_rejected_ignoring_case(self):
        response = self.client.post(reverse('students:course_add'), {'name': 'PHYSICS'})
        self.assertContains(response, 'already exists')

    def test_only_empty_courses_can_be_deleted(self):
        for course in (self.physics, self.maths):
            self.client.post(reverse('students:course_delete', args=[course.pk]))
        self.assertEqual(list(Course.objects.all()), [self.physics])


class DjangoAdminTests(CampusTestCase):
    def test_bulk_delete_removes_logins(self):
        boss = User.objects.create_superuser('root', password='x')
        self.client.force_login(boss)
        self.client.post(
            reverse('admin:students_student_changelist'),
            {'action': 'delete_selected', '_selected_action': self.student.pk, 'post': 'yes'},
        )
        self.assertFalse(User.objects.filter(pk=self.user.pk).exists())
