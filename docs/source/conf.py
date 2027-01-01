"""Configure Sphinx documentation for the News Application."""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# Locate the Django project root.
BASE_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE_DIR))

# Load local environment variables when available.
load_dotenv(BASE_DIR / ".env")

# Provide safe fallback values for documentation builds.
os.environ.setdefault("DJANGO_SECRET_KEY", "sphinx-documentation-placeholder")
os.environ.setdefault("DJANGO_DEBUG", "0")
os.environ.setdefault("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")

os.environ.setdefault("MYSQL_DATABASE", "news_application")
os.environ.setdefault("MYSQL_USER", "news_user")
os.environ.setdefault("MYSQL_PASSWORD", "documentation-placeholder")
os.environ.setdefault("MYSQL_HOST", "127.0.0.1")
os.environ.setdefault("MYSQL_PORT", "3306")

os.environ.setdefault("DEFAULT_FROM_EMAIL", "docs@example.com")
os.environ.setdefault("INTERNAL_API_SECRET", "documentation-placeholder")
os.environ.setdefault(
    "INTERNAL_API_URL",
    "http://127.0.0.1:8000/api/approved/",
)

# Initialise Django for automatic documentation.
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django  # noqa: E402
django.setup()

# Project information.
project = "News Application"
copyright = "2026, Sive Myolwa"
author = "Sive Myolwa"
release = "1.0"

# Sphinx extensions.
extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
]

autosummary_generate = True
autodoc_default_options = {
    "members": True,
    "undoc-members": False,
    "show-inheritance": True,
}

# General configuration.
templates_path = ["_templates"]
exclude_patterns = ["_build"]

# HTML output.
html_theme = "sphinx_rtd_theme"
html_static_path = []
