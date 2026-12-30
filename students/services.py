"""Operations that must keep a student record and its login account in step."""

from django.contrib.auth import get_user_model
from django.db import transaction


@transaction.atomic
def create_account(student, username, password):
    """Create a login for ``student`` and save the student linked to it."""
    student.user = get_user_model().objects.create_user(
        username=username,
        password=password,
        email=student.email,
    )
    student.save()
    return student.user


def sync_account_email(student):
    """Copy the student's email onto the linked login account, if any."""
    user = student.user
    if user and user.email != student.email:
        user.email = student.email
        user.save(update_fields=['email'])


@transaction.atomic
def delete_student(student):
    """Delete a student and their login, but never a staff member's login."""
    user = student.user
    student.delete()
    if user and not (user.is_staff or user.is_superuser):
        user.delete()
