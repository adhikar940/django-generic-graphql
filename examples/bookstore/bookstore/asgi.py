"""
ASGI config for the bookstore example project.
"""

import os
import sys
from pathlib import Path

# Allow running directly from the repository without prior `pip install -e .`
repo_src = Path(__file__).resolve().parents[3] / "src"
if repo_src.exists() and str(repo_src) not in sys.path:
    sys.path.insert(0, str(repo_src))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bookstore.settings")

from django.core.asgi import get_asgi_application

application = get_asgi_application()
