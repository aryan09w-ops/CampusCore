from django.db import migrations


def text_to_course(apps, schema_editor):
    """Turn each distinct course name into a Course, ignoring case and spacing."""
    Course = apps.get_model('students', 'Course')
    Student = apps.get_model('students', 'Student')

    courses = {}
    for student in Student.objects.order_by('pk'):
        name = ' '.join(student.course.split()) or 'Unassigned'
        key = name.lower()
        if key not in courses:
            courses[key] = Course.objects.create(name=name)
        Student.objects.filter(pk=student.pk).update(course_ref=courses[key])


def course_to_text(apps, schema_editor):
    Student = apps.get_model('students', 'Student')
    for student in Student.objects.select_related('course_ref'):
        Student.objects.filter(pk=student.pk).update(course=student.course_ref.name)


class Migration(migrations.Migration):

    dependencies = [
        ('students', '0005_course_and_timestamps'),
    ]

    operations = [
        migrations.RunPython(text_to_course, course_to_text),
    ]
