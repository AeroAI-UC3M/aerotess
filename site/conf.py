"""Sphinx configuration of the AeroTESS documentation. Build it with build_site.py, not directly."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "_ext"))

project = "AeroTESS"
author = "Rodrigo Castellanos"
copyright = "2026 Rodrigo Castellanos"
language = "en"
extensions = ["myst_parser", "aerotess_site"]
exclude_patterns = ["_generated", "_ext", "_diagrams"]
aerotess_values = json.loads((HERE / "_generated/values.json").read_text(encoding="utf-8"))
release = version = aerotess_values["version"]

myst_enable_extensions = ["attrs_block", "attrs_inline", "colon_fence", "deflist"]
myst_heading_anchors = 3
smartquotes = False
highlight_language = "text"
suppress_warnings = ["misc.highlighting_failure"]

html_theme = "furo"
html_title = "AeroTESS"
templates_path = ["_templates"]
html_static_path = ["_static"]
html_css_files = ["site.css", "params.css"]
html_js_files = ["site.js", "params.js"]
html_favicon = "_static/favicon.svg"
html_show_sourcelink = False
html_copy_source = False
html_show_sphinx = False
html_use_index = False
html_last_updated_fmt = None
html_theme_options = {
    "light_logo": "logo-light.svg",
    "dark_logo": "logo-dark.svg",
    "sidebar_hide_name": True,
    "navigation_with_keys": True,
    "top_of_page_buttons": [],
    "light_css_variables": {
        "color-brand-primary": "#011577",
        "color-brand-content": "#0b2bb0",
        "color-brand-visited": "#4a2f8f",
        "color-accent": "#EC6A1E",
    },
    "dark_css_variables": {
        "color-brand-primary": "#aebcff",
        "color-brand-content": "#9fb0ff",
        "color-brand-visited": "#c5b3ff",
        "color-accent": "#EC6A1E",
    },
}
