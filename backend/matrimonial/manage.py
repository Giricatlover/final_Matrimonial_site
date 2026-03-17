#!/usr/bin/env python
import os
import sys

def main():
    """Run administrative tasks."""
    # ✅ Add this — ensures Django can find 'core' and 'apps' packages
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    if BASE_DIR not in sys.path:
        sys.path.append(BASE_DIR)

    # ✅ Ensure correct settings module
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')

    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
