#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "Django>=6.0,<6.1",
#     "django-filter>=25.0",
#     "django-htmx>=1.23",
# ]
# ///
"""Django's command-line utility for administrative tasks.

Works two ways:
  * with a virtualenv:  python manage.py <command>
  * with uv (no setup): uv run manage.py <command>   # PEP 723 header above
"""
import os
import sys


def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
