"""Sphinx extension of this site: values of the runs in the pages, the frame of the viewer, the language of a page.

Markers in the Markdown sources (also inside code blocks):
    @{first:aircraft.mTOM|0}        a result of the run `first`, with 0 decimals
    @{first:aircraft.mTOM/1000|1}   divided by 1000 (or *100), with 1 decimal
    @{calc:first.sum|0}             a value computed by build_site.py from the runs
    @{console:first}                what a command printed
A marker without a value stops the build.
"""
import json
import os
import re
from pathlib import Path

from docutils import nodes
from sphinx.util.docutils import SphinxDirective

MARKER = re.compile(r"@\{(?P<run>[a-z_0-9]+)(?::(?P<name>[A-Za-z0-9_.]+))?(?:(?P<op>[/*])(?P<factor>\d+))?(?:\|(?P<fmt>[+]?\d))?\}"
                    r"(?P<gap> (?=(?:kg|km|m²|m|N|t|%)(?![\w²])))?")          # number and unit stay on one line
THIN = "\u202f"                                          # narrow no-break space between thousands


def number(value, fmt, spanish):
    """fmt: number of decimals, with a leading + for a sign."""
    text = ("{:+,.%sf}" if fmt.startswith("+") else "{:,.%sf}") % fmt.lstrip("+")
    text = text.format(value).replace(",", THIN).replace("-", "\u2212")
    return text.replace(".", ",") if spanish else text


def is_spanish(docname):
    return docname.startswith("es/")


def fill(app, docname, source):
    data, used = app.config.aerotess_values, app.env.aerotess_used

    def one(m):
        return text_of(m) + ("\u00a0" if m["gap"] else "")

    def text_of(m):
        run, name = m["run"], m["name"]
        if run == "console":
            return data["console"][name]
        if run in ("version", "date", "year", "study") and name is None:
            return data[run].rstrip()
        value = data["calc"][name] if run == "calc" else data["runs"][run][name]
        value = float(value)
        if m["op"]:
            value = value / int(m["factor"]) if m["op"] == "/" else value * int(m["factor"])
        text = number(value, m["fmt"], is_spanish(docname))
        used.append([docname, m[0].rstrip(), text])
        return text
    source[0] = MARKER.sub(one, source[0])
    if "@{" in source[0]:
        raise ValueError("%s: marker not understood: %s" % (docname, source[0].split("@{")[1][:60]))


class Aircraft(SphinxDirective):
    """{aircraft} RUN: the viewer page of a run in a frame, with a link to open it alone."""
    required_arguments = 1
    option_spec = {"title": str, "link": str}

    def run(self):
        up = "../" * self.env.docname.count("/")
        page = "%s_static/viewer/%s.html" % (up, self.arguments[0])
        title = nodes.Text(self.options["title"]).astext().replace('"', "&quot;")
        html = ('<figure class="aircraft"><iframe src="%s#embed" data-viewer="%s" title="%s" loading="lazy"></iframe>'
                '<figcaption>%s <a href="%s">%s</a></figcaption></figure>'
                % (page, page, title, title, page, self.options.get("link", "Open it on its own page")))
        return [nodes.raw("", html, format="html")]


def page_context(app, pagename, templatename, context, doctree):
    context["language"] = "es" if is_spanish(pagename) else "en"
    context["spanish"] = is_spanish(pagename)


def write_used(app, exception):
    if exception is None:
        path = Path(app.srcdir) / "_generated/used.json"
        path.write_text(json.dumps(sorted(app.env.aerotess_used), indent=1, ensure_ascii=False), encoding="utf-8")


def setup(app):
    app.add_config_value("aerotess_values", {}, "")
    app.add_directive("aircraft", Aircraft)
    app.connect("builder-inited", lambda app: setattr(app.env, "aerotess_used", []))
    app.connect("source-read", fill)
    app.connect("html-page-context", page_context)
    app.connect("build-finished", write_used)
    return {"version": "1", "parallel_read_safe": False, "parallel_write_safe": True}
