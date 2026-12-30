from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Send anonymous users to login; answer 403 to signed-in non-staff."""

    def test_func(self):
        return self.request.user.is_staff


class ActiveAccountMixin(LoginRequiredMixin):
    """Sign out non-staff users whose student record is missing or inactive.

    The login form already checks this, but a student can be deactivated
    while they still have an open session.
    """

    def dispatch(self, request, *args, **kwargs):
        user = request.user
        if user.is_authenticated and not user.is_staff:
            student = getattr(user, 'student_profile', None)
            if student is None or not student.is_active:
                logout(request)
                messages.error(request, 'Your student account is not active.')
                return redirect('students:student_login')
        return super().dispatch(request, *args, **kwargs)
