from django.test import override_settings
from django.urls import reverse

from .base import PASSWORD, CampusTestCase


class LoginTests(CampusTestCase):
    def login(self, view, username, **extra):
        return self.client.post(
            reverse(f'students:{view}'),
            {'username': username, 'password': PASSWORD, **extra},
            follow=True,
        )

    def test_each_role_lands_on_its_home_page(self):
        self.assertRedirects(
            self.login('admin_login', 'boss'), reverse('students:dashboard')
        )
        self.client.logout()
        self.assertRedirects(
            self.login('student_login', 'asha'), reverse('students:student_profile')
        )

    def test_roles_cannot_use_each_others_login(self):
        self.assertContains(self.login('admin_login', 'asha'), 'not authorized')
        self.assertContains(self.login('student_login', 'boss'), 'administrator login')

    def test_inactive_student_is_told_why(self):
        self.student.is_active = False
        self.student.save()
        self.assertContains(self.login('student_login', 'asha'), 'account is inactive')

    def test_next_is_carried_from_landing_page_to_target(self):
        target = reverse('students:course_list')
        landing = self.client.get(target, follow=True)
        self.assertContains(landing, f'{reverse("students:admin_login")}?next=%2Fcourses%2F')
        self.assertRedirects(self.login('admin_login', 'boss', next=target), target)

    def test_external_next_is_ignored(self):
        response = self.login('admin_login', 'boss', next='https://evil.example/')
        self.assertRedirects(response, reverse('students:dashboard'))


class PermissionTests(CampusTestCase):
    def staff_urls(self):
        return [
            reverse('students:dashboard'),
            *(reverse(f'students:{name}') for name in (
                'student_list', 'student_add', 'course_list', 'course_add',
            )),
            *(reverse(f'students:student_{name}', args=[self.student.pk]) for name in (
                'detail', 'edit', 'delete',
            )),
            *(reverse(f'students:course_{name}', args=[self.physics.pk]) for name in (
                'edit', 'delete',
            )),
        ]

    def test_staff_pages(self):
        for url in self.staff_urls():
            with self.subTest(url=url):
                self.client.logout()
                self.assertRedirects(
                    self.client.get(url),
                    f'{reverse("students:role_selection")}?next={url}',
                )
                self.client.force_login(self.user)
                self.assertEqual(self.client.get(url).status_code, 403)
                self.client.force_login(self.staff)
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_deactivated_student_loses_open_session(self):
        self.client.force_login(self.user)
        self.student.is_active = False
        self.student.save()
        for name in ('student_profile', 'password_change'):
            with self.subTest(name=name):
                self.client.force_login(self.user)
                response = self.client.get(reverse(f'students:{name}'), follow=True)
                self.assertRedirects(response, reverse('students:student_login'))
                self.assertContains(response, 'not active')
                self.assertNotIn('_auth_user_id', self.client.session)

    def test_profile_shows_only_own_record(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('students:student_profile'))
        self.assertContains(response, 'Asha Rao')
        self.assertContains(response, 'Physics')

    def test_password_change_uses_our_template_and_works(self):
        self.client.force_login(self.user)
        url = reverse('students:password_change')
        self.assertTemplateUsed(self.client.get(url), 'students/password_change.html')
        new = 'another-long-passphrase'
        response = self.client.post(
            url,
            {'old_password': PASSWORD, 'new_password1': new, 'new_password2': new},
            follow=True,
        )
        self.assertContains(response, 'Your password has been changed.')
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(new))

    @override_settings(DEBUG=False)
    def test_missing_page_uses_custom_404(self):
        self.assertContains(
            self.client.get('/nope/'), 'Page not found', status_code=404
        )
