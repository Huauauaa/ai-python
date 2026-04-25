# Sphinx configuration for ai-python.
from pathlib import Path
import sys

project = "ai-python"
copyright = "2026, ai-python authors"
author = "ai-python authors"

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.viewcode",
    "sphinx_rtd_theme",
]

templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

html_theme = "sphinx_rtd_theme"
html_static_path = ["_static"]

# Allow autodoc to import `main` from the repository root.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
