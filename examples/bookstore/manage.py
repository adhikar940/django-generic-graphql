#!/usr/bin/env python
"""Django's command-line utility for administrative tasks in the bookstore example."""

import os
import sys
from pathlib import Path


def main():
    # Allow running directly from the repository without prior `pip install -e .`
    repo_src = Path(__file__).resolve().parents[2] / "src"
    if repo_src.exists() and str(repo_src) not in sys.path:
        sys.path.insert(0, str(repo_src))

    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bookstore.settings")
    from django.core.management import execute_from_command_line

    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
