import os
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django

django.setup()

from django.core.management import call_command


def main():
    call_command('migrate', interactive=False)
    call_command('seed_demo')


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print(f'Build step failed: {exc}', file=sys.stderr)
        raise
