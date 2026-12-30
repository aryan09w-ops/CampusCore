import django.db.models.deletion
import django.db.models.functions.text
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('students', '0006_populate_courses'),
    ]

    operations = [
        # The default is what makes removing the column reversible.
        migrations.AlterField(
            model_name='student',
            name='course',
            field=models.CharField(default='', max_length=100),
        ),
        migrations.RemoveField(model_name='student', name='course'),
        migrations.RenameField(model_name='student', old_name='course_ref', new_name='course'),
        migrations.AlterField(
            model_name='student',
            name='course',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='students', to='students.course'),
        ),
        migrations.AlterField(
            model_name='student',
            name='is_active',
            field=models.BooleanField(default=True, verbose_name='active'),
        ),
        migrations.AlterModelOptions(
            name='student',
            options={'ordering': ['name', 'pk']},
        ),
        migrations.AddConstraint(
            model_name='course',
            constraint=models.UniqueConstraint(django.db.models.functions.text.Lower('name'), name='course_name_ci_unique', violation_error_message='A course with this name already exists.'),
        ),
        migrations.AddConstraint(
            model_name='student',
            constraint=models.UniqueConstraint(django.db.models.functions.text.Lower('email'), name='student_email_ci_unique', violation_error_message='A student with this email already exists.'),
        ),
    ]
