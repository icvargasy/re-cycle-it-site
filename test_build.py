"""Unit tests for the static website compilation and validation.

Verifies that HTML layout templates compile correctly into appropriate language
subdirectories and relative links resolve as expected.
"""

import os
import pytest
from bs4 import BeautifulSoup
import build


def test_relative_url_generation() -> None:
    """Verifies that relative URLs are correctly calculated across page depths."""
    # From English Home (depth 0) to English Join (depth 1)
    assert build.get_relative_url("en", "index", "en", "join") == "join/"
    
    # From English Join (depth 1) to English Home (depth 0)
    assert build.get_relative_url("en", "join", "en", "index") == "../index.html"
    
    # From German Join (depth 2) to German Home (depth 1)
    assert build.get_relative_url("de", "join", "de", "index") == "../../de/"
    
    # From German Join (depth 2) to English Join (depth 1)
    assert build.get_relative_url("de", "join", "en", "join") == "../../join/"
    
    # From French Contact (depth 2) to German Join (depth 2)
    assert build.get_relative_url("fr", "contact", "de", "join") == "../../de/join/"


def test_build_outputs_exist() -> None:
    """Verifies that all compiled HTML and CSS files exist after running compiler."""
    # Run the compiler
    build.compile_pages()

    # Define all expected output files
    expected_files = [
        "index.html",
        "about/index.html",
        "join/index.html",
        "contact/index.html",
        "de/index.html",
        "de/about/index.html",
        "de/join/index.html",
        "de/contact/index.html",
        "fr/index.html",
        "fr/about/index.html",
        "fr/join/index.html",
        "fr/contact/index.html",
        "it/index.html",
        "it/about/index.html",
        "it/join/index.html",
        "it/contact/index.html",
        "assets/style.css",
        "sitemap.xml",
        "robots.txt",
    ]

    for file_path in expected_files:
        assert os.path.exists(file_path), f"Expected compiled file {file_path} is missing."


def test_html_lang_and_metadata() -> None:
    """Verifies lang, meta description, and title are injected correctly per language."""
    # Run the compiler
    build.compile_pages()

    # Check German Homepage
    with open("de/index.html", "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")
        assert soup.html.get("lang") == "de"
        assert "Kreislauf" in soup.title.string
        meta_desc = soup.find("meta", attrs={"name": "description"})
        assert meta_desc is not None
        assert "Kreislaufplattform" in meta_desc.get("content")

    # Check French Join Page
    with open("fr/join/index.html", "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")
        assert soup.html.get("lang") == "fr"
        assert "Rejoindre l'échange" in soup.title.string

    # Check Italian About Page
    with open("it/about/index.html", "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")
        assert soup.html.get("lang") == "it"
        assert "Chi siamo" in soup.title.string
        meta_desc = soup.find("meta", attrs={"name": "description"})
        assert meta_desc is not None
        assert "SIA 430" in meta_desc.get("content")


def test_relative_asset_paths() -> None:
    """Verifies stylesheet and image links resolve to correct relative paths depending on page depth."""
    # Run the compiler
    build.compile_pages()

    # Root index (depth 0)
    with open("index.html", "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")
        link = soup.find("link", href=lambda h: h and "style.css" in h)
        assert link is not None
        assert link.get("href") == "./assets/style.css"
        img = soup.find("img", class_="logo-icon")
        assert img.get("src") == "./assets/logo_only.png"

    # Root Join (depth 1)
    with open("join/index.html", "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")
        link = soup.find("link", href=lambda h: h and "style.css" in h)
        assert link is not None
        assert link.get("href") == "../assets/style.css"
        img = soup.find("img", class_="logo-icon")
        assert img.get("src") == "../assets/logo_only.png"

    # German Join (depth 2)
    with open("de/join/index.html", "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")
        link = soup.find("link", href=lambda h: h and "style.css" in h)
        assert link is not None
        assert link.get("href") == "../../assets/style.css"
        img = soup.find("img", class_="logo-icon")
        assert img.get("src") == "../../assets/logo_only.png"


def test_form_fields_and_actions() -> None:
    """Verifies that forms have correct target action URLs and hidden field mappings."""
    # Run the compiler
    build.compile_pages()

    # Verify Join Form fields
    with open("join/index.html", "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")
        form = soup.find("form", id="intake-form")
        assert form is not None
        assert form.get("action") == "https://docs.google.com/forms/d/e/1FAIpQLSfHXTHrEtz8S6JT-PSIy8hxLFBhlRy5rLPMf2ADBvtbP9mcuw/formResponse"
        
        # Verify hidden inputs or standard fields
        email_input = form.find("input", attrs={"name": "emailAddress"})
        assert email_input is not None
        
        name_input = form.find("input", attrs={"name": "entry.1559659760"})
        assert name_input is not None

        objective_radio = form.find("input", attrs={"name": "entry.478622118", "value": "I have equipment to move: (I want to sell, donate, or recycle surplus assets)."})
        assert objective_radio is not None

    # Verify Contact Form fields
    with open("contact/index.html", "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")
        form = soup.find("form", id="contact-form")
        assert form is not None
        assert form.get("action") == "https://docs.google.com/forms/d/e/1FAIpQLSehdjOCCRwS8d4gQ-_fUHnkrvvPSv7bxFw-_4KrGEWA6E3Ixw/formResponse"

        email_input = form.find("input", attrs={"name": "emailAddress"})
        assert email_input is not None

        message_textarea = form.find("textarea", attrs={"name": "entry.896497500"})
        assert message_textarea is not None


def test_bento_grid_and_icons() -> None:
    """Verifies that the compiled index page contains the Bento Grid and custom card elements."""
    build.compile_pages()

    with open("index.html", "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")
        
        # Check Bento grid class exists
        grid = soup.find(class_="bento-grid")
        assert grid is not None
        
        # Check that we have exactly 4 bento cards
        cards = grid.find_all(class_="bento-card")
        assert len(cards) == 4
        
        # Check that the compliance card is present
        highlight_card = grid.find(class_="highlight-card")
        assert highlight_card is not None
        
        # Check that SVG icons have a 1.5px stroke weight
        svgs = soup.find_all("svg", class_="feature-icon")
        assert len(svgs) >= 4
        for svg in svgs:
            assert svg.get("stroke-width") == "1.5"


def test_editorial_and_disclaimer() -> None:
    """Verifies that the compiled homepage and about page contain the editorial narrative and transparent independence statement."""
    build.compile_pages()

    # Check root index.html
    with open("index.html", "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")
        section = soup.find("section", class_="home-compliance-mission-section")
        assert section is not None
        
        # Verify presence of numbers 01, 02, 03
        numbers = [span.text.strip() for span in section.find_all(class_="editorial-number")]
        assert numbers == ["01", "02", "03"]

    # Check root about/index.html
    with open("about/index.html", "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")
        section = soup.find("section", class_="about-narrative-section")
        assert section is not None
        
        # Verify no card style exists (no bento-grid / bento-card inside content section)
        assert section.find(class_="bento-grid") is None
        assert section.find(class_="bento-card") is None
        
        # Verify independence statement in narrative
        text = section.text.lower()
        assert "independent" in text
        assert "swiss pv circle" in text
        
        # Verify stats grid presence
        stats_grid = section.find(class_="about-stats-grid")
        assert stats_grid is not None
        stat_cards = stats_grid.find_all(class_="stat-card")
        assert len(stat_cards) == 3


def test_no_unsubstituted_placeholders() -> None:
    """Verifies that none of the compiled static HTML pages contain raw template placeholders.

    This ensures that all template variables (e.g. {{key}}) were properly replaced
    by the build compiler.
    """
    build.compile_pages()
    
    # List of all compiled HTML paths to check
    languages = ["", "de/", "fr/", "it/"]
    pages = ["index.html", "about/index.html", "join/index.html", "contact/index.html"]
    
    for lang in languages:
        for page in pages:
            file_path = os.path.join(lang, page)
            if os.path.exists(file_path):
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                    # Check for any remaining "{{ " or "{{" that might indicate an unreplaced tag
                    assert "{{" not in content, f"Placeholder tag found in compiled file: {file_path}"



