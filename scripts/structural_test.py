#!/usr/bin/env python3
"""
Post-build structural assertions on Daily Clamour output.

Catches the regressions that the size-gate misses: silent section
disappearance, leaked Jinja2 template variables, malformed about-page
version, a missing or unlinked stylesheet, scoring threshold collapse.

Run this against a freshly-built output/ directory. Exits 0 if all
assertions pass, 1 with a per-failure summary otherwise.

Reads:
    config.py                — SECTIONS, EDITION_SIZE (via ast, no exec)
    output/index.html        — rendered edition
    output/about.html        — about page
    output/static/css/       — the theme stylesheet the pages link
    data/run_sheet.json      — engine's per-section article counts

Optional env vars:
    FISHWRAP_VERSION         — if set, asserted to appear in about.html
"""
import ast
import json
import os
import re
import sys


def fail(msg):
    print(f"❌ {msg}", file=sys.stderr)


def ok(msg):
    print(f"✅ {msg}")


def load_config_static_values():
    """Parse config.py via ast (no execution) to extract SECTIONS + EDITION_SIZE."""
    with open('config.py') as f:
        tree = ast.parse(f.read())

    sections = None
    edition_size = None
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if not isinstance(target, ast.Name):
                    continue
                if target.id == 'SECTIONS':
                    sections = ast.literal_eval(node.value)
                elif target.id == 'EDITION_SIZE':
                    edition_size = ast.literal_eval(node.value)
    return sections, edition_size


def main():
    errors = []

    sections, edition_size = load_config_static_values()
    if sections is None:
        fail("could not extract SECTIONS from config.py")
        return 1
    if edition_size is None:
        fail("could not extract EDITION_SIZE from config.py")
        return 1

    # --- output/index.html ---
    index_path = 'output/index.html'
    if not os.path.exists(index_path):
        fail(f"{index_path} does not exist")
        return 1
    with open(index_path, encoding='utf-8') as f:
        index_html = f.read()

    # All section titles appear in HTML
    missing = [s.get('title', '?') for s in sections
               if s.get('title') and s['title'] not in index_html]
    if missing:
        errors.append(f"section titles missing from index.html: {missing}")
    else:
        ok(f"all {len(sections)} section titles present in index.html")

    # No leaked Jinja2 template variables
    leaks = [tok for tok in ('{{', '}}', '{% ', ' %}') if tok in index_html]
    if leaks:
        errors.append(f"Jinja2 template artifacts leaked into index.html: {leaks}")
    else:
        ok("no leaked Jinja2 template variables in index.html")

    # The stylesheet is linked, shipped, and its own assets resolve. fishwrap
    # stopped inlining theme CSS in 2.0.1; an unlinked or missing stylesheet
    # publishes an unstyled paper.
    css_href = 'static/css/style.css'
    css_path = os.path.join('output', css_href)
    if f'href="{css_href}"' not in index_html:
        errors.append(f"index.html does not link {css_href}")
    elif not os.path.exists(css_path):
        errors.append(f"{css_path} is missing (theme static assets not copied?)")
    elif os.path.getsize(css_path) < 1000:
        errors.append(f"{css_path} suspiciously small: {os.path.getsize(css_path)} bytes (<1000)")
    else:
        ok(f"stylesheet linked and present: {css_path}, {os.path.getsize(css_path)} bytes")
        with open(css_path, encoding='utf-8') as f:
            css_urls = re.findall(r"url\(['\"]?([^'\")]+)['\"]?\)", f.read())
        missing_assets = [u for u in css_urls
                          if not u.startswith(('http:', 'https:', 'data:'))
                          and not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(css_path), u)))]
        if missing_assets:
            errors.append(f"stylesheet references files that are not in output/: {missing_assets}")
        else:
            ok(f"all {len(css_urls)} url() references in the stylesheet resolve")

    # --- data/run_sheet.json (per-section article counts) ---
    run_sheet_path = 'data/run_sheet.json'
    if not os.path.exists(run_sheet_path):
        errors.append(f"{run_sheet_path} not produced — engine pipeline didn't complete?")
    else:
        with open(run_sheet_path) as f:
            run_sheet = json.load(f)

        for section in sections:
            sid = section.get('id')
            if not sid:
                continue
            expected = edition_size.get(sid, 0) if isinstance(edition_size, dict) else 0
            if sid not in run_sheet:
                errors.append(f"section '{sid}' missing from run_sheet.json")
                continue
            actual = len(run_sheet[sid]) if isinstance(run_sheet[sid], list) else 0
            if actual == 0:
                errors.append(f"section '{sid}': 0 articles (catastrophic — feed/scoring failure)")
            elif actual < expected * 0.5:
                errors.append(f"section '{sid}': {actual} articles, expected ~{expected} (>50% drop)")
            elif actual > expected:
                errors.append(f"section '{sid}': {actual} articles, expected at most {expected} (engine overshoot)")
            else:
                ok(f"section '{sid}': {actual} articles (expected {expected})")

    # --- output/about.html ---
    about_path = 'output/about.html'
    if not os.path.exists(about_path):
        errors.append(f"{about_path} does not exist")
    else:
        with open(about_path, encoding='utf-8') as f:
            about_html = f.read()

        # Has a version-shaped string
        version_match = re.search(r'\b(\d+\.\d+\.\d+(?:-[a-z]+\d*)?)\b', about_html)
        if not version_match:
            errors.append("no version-shaped string (X.Y.Z) found in about.html")
        elif 'Unknown' in about_html:
            errors.append("about.html contains literal 'Unknown' — silent-fallback regression?")
        else:
            ok(f"about.html includes version: {version_match.group(1)}")

        if f'href="{css_href}"' not in about_html:
            errors.append(f"about.html does not link {css_href}")
        else:
            ok(f"about.html links {css_href}")

        # No leaked Jinja
        about_leaks = [tok for tok in ('{{', '}}') if tok in about_html]
        if about_leaks:
            errors.append(f"Jinja2 template artifacts leaked into about.html: {about_leaks}")
        else:
            ok("no leaked Jinja2 template variables in about.html")

        # Optional: if FISHWRAP_VERSION env is set, must match what's in about.html
        fwv_env = os.environ.get('FISHWRAP_VERSION')
        if fwv_env:
            if fwv_env not in about_html:
                errors.append(f"FISHWRAP_VERSION='{fwv_env}' (from env) not present in about.html")
            else:
                ok(f"about.html contains env-passed FISHWRAP_VERSION: {fwv_env}")

    if errors:
        print("\n--- Failures ---", file=sys.stderr)
        for e in errors:
            print(f"❌ {e}", file=sys.stderr)
        return 1

    print("\nAll structural assertions passed.")
    return 0


if __name__ == '__main__':
    sys.exit(main())
