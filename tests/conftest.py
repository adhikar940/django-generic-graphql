import os
import django
from django.core.management import call_command
import pytest

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tests.test_settings")
django.setup()


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    """Initializes in-memory database schema for all tests."""
    call_command("migrate", run_syncdb=True, verbosity=0)
