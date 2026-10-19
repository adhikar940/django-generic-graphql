#!/usr/bin/env python
"""
Standalone test runner for django-generic-graphql.
Can be executed with:
    python runtests.py
"""

import sys
import os
import asyncio

# Ensure src and root are in python path
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(ROOT_DIR, "src")
sys.path.insert(0, SRC_DIR)
sys.path.insert(0, ROOT_DIR)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tests.test_settings")

import django
from django.core.management import call_command

django.setup()
call_command("migrate", run_syncdb=True, verbosity=0)

from tests.test_engine import (
    test_sync_db_operations,
    test_schema_generation,
    test_async_read_operations,
    test_graphql_execution,
    test_pluggable_cache_backend,
)


def run_all():
    print("🚀 Running django-generic-graphql test suite...\n")

    print("1. Testing sync write operations...")
    test_sync_db_operations()
    print("   ✅ Sync operations passed.\n")

    print("2. Testing schema generation...")
    test_schema_generation()
    print("   ✅ Schema generation passed.\n")

    print("3. Testing async queries & filters...")
    asyncio.run(test_async_read_operations())
    print("   ✅ Async read operations passed.\n")

    print("4. Testing GraphQL queries & mutations...")
    asyncio.run(test_graphql_execution())
    print("   ✅ GraphQL execution passed.\n")

    print("5. Testing cache layer...")
    asyncio.run(test_pluggable_cache_backend())
    print("   ✅ Pluggable cache tests passed.\n")

    print("🎉 ALL TESTS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    run_all()
