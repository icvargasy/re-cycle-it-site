"""Static site compiler for the re-cycle-it B2B circular tech exchange portal.

This script compiles localized HTML pages from templates in src/ and saves
them in the root and localized subdirectories to support clean URL routing.
"""

import json
import os
import shutil
import sys
from typing import Dict, Any


def get_relative_url(current_lang: str, current_page: str, target_lang: str, target_page: str) -> str:
    """Calculates the relative URL path from the current page to the target page.

    Args:
        current_lang: The ISO code of the current page language (en, de, fr, it).
        current_page: The filename identifier of the current page (index, join, contact).
        target_lang: The ISO code of the target page language.
        target_page: The filename identifier of the target page.

    Returns:
        A relative URL path string.
    """
    depth = 0
    if current_lang != "en":
        depth += 1
    if current_page != "index":
        depth += 1

    prefix = "/".join([".."] * depth) if depth > 0 else "."

    if target_lang == "en":
        if target_page == "index":
            target_path = "index.html"
        else:
            target_path = f"{target_page}/"
    else:
        if target_page == "index":
            target_path = f"{target_lang}/"
        else:
            target_path = f"{target_lang}/{target_page}/"

    url = f"{prefix}/{target_path}" if prefix != "." else target_path
    return url


def load_translations(path: str) -> Dict[str, Dict[str, str]]:
    """Loads the translations dictionary from a JSON file.

    Args:
        path: Absolute or relative path to the translations.json file.

    Returns:
        A nested dictionary structure containing language dictionaries.

    Raises:
        FileNotFoundError: If the file does not exist.
        json.JSONDecodeError: If the file contains invalid JSON.
    """
    try:
        with open(path, "r", encoding="utf-8") as f:
            data: Dict[str, Dict[str, str]] = json.load(f)
            return data
    except FileNotFoundError as err:
        print(f"Error: Translations file not found at {path}", file=sys.stderr)
        raise err
    except json.JSONDecodeError as err:
        print(f"Error: Invalid JSON syntax in translations file at {path}", file=sys.stderr)
        raise err


def generate_sitemap(base_dir: str) -> None:
    """Generates a multilingual sitemap.xml with hreflang alternate links.

    Args:
        base_dir: The base directory of the project where sitemap.xml will be written.
    """
    languages = ["en", "de", "fr", "it"]
    pages = ["index", "about", "join", "contact"]
    base_url = "https://re-cycle-it.ch"

    sitemap_lines = [
        '<?xml version="1.0" encoding="utf-8" standalone="yes"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">'
    ]

    for page in pages:
        for lang in languages:
            # Calculate canonical URL for this language page combination
            if lang == "en":
                if page == "index":
                    loc_url = f"{base_url}/"
                else:
                    loc_url = f"{base_url}/{page}/"
            else:
                if page == "index":
                    loc_url = f"{base_url}/{lang}/"
                else:
                    loc_url = f"{base_url}/{lang}/{page}/"

            sitemap_lines.append("  <url>")
            sitemap_lines.append(f"    <loc>{loc_url}</loc>")

            # Add alternate language links (hreflang)
            for alt_lang in languages:
                if alt_lang == "en":
                    if page == "index":
                        alt_url = f"{base_url}/"
                    else:
                        alt_url = f"{base_url}/{page}/"
                else:
                    if page == "index":
                        alt_url = f"{base_url}/{alt_lang}/"
                    else:
                        alt_url = f"{base_url}/{alt_lang}/{page}/"

                sitemap_lines.append(f'    <xhtml:link rel="alternate" hreflang="{alt_lang}" href="{alt_url}"/>')

            # Add x-default pointing to English version
            if page == "index":
                default_url = f"{base_url}/"
            else:
                default_url = f"{base_url}/{page}/"
            sitemap_lines.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{default_url}"/>')

            sitemap_lines.append("  </url>")

    sitemap_lines.append("</urlset>")
    sitemap_content = "\n".join(sitemap_lines)

    sitemap_file = os.path.join(base_dir, "sitemap.xml")
    with open(sitemap_file, "w", encoding="utf-8") as f:
        f.write(sitemap_content)
    print("Generated: sitemap.xml")


def compile_pages() -> None:
    """Compiles page templates into static HTML pages in root and subdirectories."""
    # Ensure source paths are resolved relative to build.py location
    base_dir = os.path.dirname(os.path.abspath(__file__))
    src_dir = os.path.join(base_dir, "src")
    templates_dir = os.path.join(src_dir, "templates")
    pages_dir = os.path.join(src_dir, "pages")
    translations_path = os.path.join(src_dir, "translations.json")

    # Load translations and base layout
    translations = load_translations(translations_path)
    
    layout_path = os.path.join(templates_dir, "layout.html")
    with open(layout_path, "r", encoding="utf-8") as f:
        layout_tmpl = f.read()

    pages = ["index", "about", "join", "contact"]
    languages = ["en", "de", "fr", "it"]

    for lang in languages:
        dict_data = translations[lang]

        for page in pages:
            # Read page-specific template content
            page_tmpl_path = os.path.join(pages_dir, f"{page}.html")
            with open(page_tmpl_path, "r", encoding="utf-8") as f:
                page_content = f.read()

            # Determine relative path prefix to root based on file output location
            depth = 0
            if lang != "en":
                depth += 1
            if page != "index":
                depth += 1
            
            relative_prefix = "/".join([".."] * depth) if depth > 0 else "."

            # Assemble dynamic nav links for layout
            nav_links = {
                "NAV_LINK_HOME": get_relative_url(lang, page, lang, "index"),
                "NAV_LINK_ABOUT": get_relative_url(lang, page, lang, "about"),
                "NAV_LINK_JOIN": get_relative_url(lang, page, lang, "join"),
                "NAV_LINK_CONTACT": get_relative_url(lang, page, lang, "contact"),
                "NAV_ACTIVE_HOME": "active" if page == "index" else "",
                "NAV_ACTIVE_ABOUT": "active" if page == "about" else "",
                "NAV_ACTIVE_JOIN": "active" if page == "join" else "",
                "NAV_ACTIVE_CONTACT": "active" if page == "contact" else "",
            }

            # Assemble language switcher links
            lang_links = {
                "LANG_LINK_EN": get_relative_url(lang, page, "en", page),
                "LANG_LINK_DE": get_relative_url(lang, page, "de", page),
                "LANG_LINK_FR": get_relative_url(lang, page, "fr", page),
                "LANG_LINK_IT": get_relative_url(lang, page, "it", page),
                "LANG_ACTIVE_EN": "active" if lang == "en" else "",
                "LANG_ACTIVE_DE": "active" if lang == "de" else "",
                "LANG_ACTIVE_FR": "active" if lang == "fr" else "",
                "LANG_ACTIVE_IT": "active" if lang == "it" else "",
            }

            # Merge all placeholders
            page_key = "home" if page == "index" else page
            placeholders: Dict[str, str] = {
                "LANG": lang,
                "RELATIVE_PATH": relative_prefix,
                "TITLE": dict_data[f"title_{page_key}"],
                "META_DESCRIPTION": dict_data[f"meta_{page_key}"],
                "CONTENT": page_content,
                **nav_links,
                **lang_links,
            }

            # Interpolate page content first in case it contains placeholders
            interpolated_content = page_content
            for key, val in dict_data.items():
                interpolated_content = interpolated_content.replace(f"{{{{{key}}}}}", val)
            
            # Now substitute the page content back into placeholders
            placeholders["CONTENT"] = interpolated_content

            # Interpolate main layout
            final_html = layout_tmpl
            for key, val in placeholders.items():
                final_html = final_html.replace(f"{{{{{key}}}}}", val)

            # Do a second pass to translate any remaining layout placeholders
            for key, val in dict_data.items():
                final_html = final_html.replace(f"{{{{{key}}}}}", val)

            # Determine absolute output file path
            if lang == "en":
                if page == "index":
                    output_file = os.path.join(base_dir, "index.html")
                else:
                    output_file = os.path.join(base_dir, page, "index.html")
            else:
                if page == "index":
                    output_file = os.path.join(base_dir, lang, "index.html")
                else:
                    output_file = os.path.join(base_dir, lang, page, "index.html")

            # Create output directories if they don't exist
            os.makedirs(os.path.dirname(output_file), exist_ok=True)

            # Write static file
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(final_html)

            print(f"Compiled: {os.path.relpath(output_file, base_dir)}")

    # Copy style.css to assets folder
    src_css = os.path.join(src_dir, "style.css")
    dest_css_dir = os.path.join(base_dir, "assets")
    os.makedirs(dest_css_dir, exist_ok=True)
    dest_css = os.path.join(dest_css_dir, "style.css")
    shutil.copy2(src_css, dest_css)
    print("Copied: assets/style.css")

    # Generate sitemap.xml
    generate_sitemap(base_dir)

    # Copy robots.txt to root
    src_robots = os.path.join(src_dir, "robots.txt")
    if os.path.exists(src_robots):
        shutil.copy2(src_robots, os.path.join(base_dir, "robots.txt"))
        print("Copied: robots.txt")


if __name__ == "__main__":
    compile_pages()
