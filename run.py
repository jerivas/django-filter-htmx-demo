#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "Django>=6.0,<6.1",
#     "django-filter>=25.0",
#     "django-htmx>=1.23",
# ]
# ///
"""
One-command launcher for the demo:

    uv run run.py

uv reads the dependencies above (PEP 723), builds a throwaway environment,
then this script applies migrations, seeds the database the first time, and
starts the dev server. No venv, no pip install, no manage.py migrate/seed.

Pass runserver args straight through, e.g. `uv run run.py 0.0.0.0:9000`.
"""
import os
import sys

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django
from django.core.management import call_command, execute_from_command_line


def main():
    django.setup()

    # Django's autoreloader re-runs this file in a child process (RUN_MAIN=true).
    # Do the one-time setup only in the parent so we don't migrate/seed on every
    # code reload.
    if os.environ.get("RUN_MAIN") != "true":
        call_command("migrate", interactive=False, verbosity=0)
        from demo.models import Product
        if not Product.objects.exists():
            call_command("seed")

    execute_from_command_line([sys.argv[0], "runserver", *sys.argv[1:]])


if __name__ == "__main__":
    main()
