import os

from django.contrib.auth.hashers import make_password
from django.db import migrations


def create_admin_account(apps, schema_editor):
    User = apps.get_model('auth', 'User')
    username = os.getenv('DJANGO_ADMIN_USERNAME', 'admin')
    password = os.getenv('DJANGO_ADMIN_PASSWORD', 'admin123')
    email = os.getenv('DJANGO_ADMIN_EMAIL', 'admin@studyhub.ru')

    user, created = User.objects.get_or_create(
        username=username,
        defaults={
            'email': email,
            'password': make_password(password),
            'is_staff': True,
            'is_superuser': True,
            'is_active': True,
        },
    )
    if not created:
        changed = False
        if not user.is_staff:
            user.is_staff = True
            changed = True
        if not user.is_superuser:
            user.is_superuser = True
            changed = True
        if changed:
            user.save(update_fields=['is_staff', 'is_superuser'])


def remove_admin_account(apps, schema_editor):
    User = apps.get_model('auth', 'User')
    username = os.getenv('DJANGO_ADMIN_USERNAME', 'admin')
    User.objects.filter(username=username, email=os.getenv('DJANGO_ADMIN_EMAIL', 'admin@studyhub.ru')).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('courses', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_admin_account, remove_admin_account),
    ]
