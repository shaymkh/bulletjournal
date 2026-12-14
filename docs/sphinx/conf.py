"""Configuration Sphinx pour la documentation du projet Bullet Journal."""

import os
import sys

sys.path.insert(0, os.path.abspath("../.."))

project = "Bullet Journal"
copyright = "2026, Mokhtari Shayma Fassi Fehri Renoua"
author = "Mokhtari Shayma Fassi Fehri Renoua"
release = "0.1.0"

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
]

templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

language = "fr"

html_theme = "alabaster"
#html_static_path = ["_static"]
