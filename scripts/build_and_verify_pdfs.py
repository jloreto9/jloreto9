"""Build ATS-compliant trilingual PDFs from index.html and audit PDFs + README.md.

Usage:
    python -B scripts/build_and_verify_pdfs.py
    python -B scripts/build_and_verify_pdfs.py --screenshots-dir <path>
"""

from __future__ import annotations

import argparse
import functools
import http.server
import re
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright
from pypdf import PdfReader

REPO_ROOT = Path(__file__).resolve().parent.parent
LANGS = ("es", "en", "fr")

EXPECTED_HEADERS: dict[str, list[str]] = {
    "es": [
        "PERFIL PROFESIONAL",
        "HABILIDADES TÉCNICAS",
        "EXPERIENCIA PROFESIONAL",
        "PROYECTOS DESTACADOS DE IA, DATOS & FULL-STACK",
        "FORMACIÓN ACADÉMICA",
        "CERTIFICACIONES PROFESIONALES",
        "IDIOMAS",
    ],
    "en": [
        "PROFESSIONAL SUMMARY",
        "TECHNICAL SKILLS",
        "PROFESSIONAL EXPERIENCE",
        "FEATURED AI, DATA & FULL-STACK PROJECTS",
        "EDUCATION",
        "PROFESSIONAL CERTIFICATIONS",
        "LANGUAGES",
    ],
    "fr": [
        "RÉSUMÉ PROFESSIONNEL",
        "COMPÉTENCES TECHNIQUES",
        "EXPÉRIENCE PROFESSIONNELLE",
        "PROJETS CLÉS EN IA, DATA & FULL-STACK",
        "FORMATION ACADÉMIQUE",
        "CERTIFICATIONS PROFESSIONNELLES",
        "LANGUES",
    ],
}

REQUIRED_URLS = (
    "linkedin.com/in/jorgeloreto",
    "github.com/jloreto9",
    "jloreto9.github.io/jloreto9",
    "republicaraquistapp.com",
)

REQUIRED_ATS_KEYWORDS = (
    "FMVA",
    "EBITDA",
    "Python",
    "SQL",
    "BigQuery",
    "PostgreSQL",
    "Looker",
    "Power BI",
    "Prophet",
    "Next.js",
    "React",
    "TypeScript",
    "FastAPI",
    "Docker",
    "Supabase",
    "n8n",
    "Anthropic",
    "OpenAI",
    "Playwright",
    "SHA-256",
    "Monte Carlo",
    "REST",
)

FORBIDDEN_GLOBAL = (
    "pelota binaria",
    "pelotabinaria",
    "oroskin.vercel.app",
    "lidom-360.vercel.app",
    "srv929207",
    "streamlit.app",
    "republicaraquistapp.vercel.app",
)

FORBIDDEN_BY_LANG: dict[str, tuple[str, ...]] = {
    "en": (
        "Presente",
        "Ver App en Vivo",
        "Plataforma de Sports Analytics",
        "Formación Académica",
        "Certificaciones Profesionales",
        "Habilidades Técnicas",
        "Líder de Inteligencia",
        "Proyectos Destacados",
        "Control Financiero Corporativo",
    ),
    "fr": (
        "Presente",
        "Ver App en Vivo",
        "Plataforma de Sports Analytics",
        "Formación Académica",
        "Professional Experience",
        "Technical Skills",
        "Líder de Inteligencia",
        "Proyectos Destacados",
        "Control Financiero Corporativo",
    ),
}


def start_static_server(directory: Path) -> tuple[http.server.ThreadingHTTPServer, int]:
    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, format: str, *args: object) -> None:
            return

    handler = functools.partial(QuietHandler, directory=str(directory))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, port


def build_pdfs(port: int, screenshots_dir: Path | None = None) -> None:
    if screenshots_dir is not None:
        screenshots_dir.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=2)
        page = context.new_page()

        for lang in LANGS:
            url = f"http://127.0.0.1:{port}/index.html?lang={lang}"
            page.goto(url, wait_until="networkidle")
            page.evaluate("() => document.fonts.ready")

            html_lang = page.evaluate("() => document.documentElement.lang")
            if html_lang != lang:
                raise AssertionError(f"Expected <html lang='{lang}'>, got '{html_lang}'")

            # Screen mode must still show the profile photo
            photo_visible = page.locator(".photo-wrap img").is_visible()
            if not photo_visible:
                raise AssertionError(f"Profile photo is not visible in web view for lang={lang}")

            if screenshots_dir is not None and lang in ("es", "en"):
                page.screenshot(path=str(screenshots_dir / f"web_desktop_{lang}.png"), full_page=True)

            if screenshots_dir is not None and lang == "es":
                mobile = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
                mpage = mobile.new_page()
                mpage.goto(url, wait_until="networkidle")
                mpage.evaluate("() => document.fonts.ready")
                mpage.screenshot(path=str(screenshots_dir / "web_mobile_es.png"), full_page=True)
                mobile.close()

            pdf_path = REPO_ROOT / f"cv-{lang}.pdf"
            page.pdf(
                path=str(pdf_path),
                format="Letter",
                print_background=True,
                prefer_css_page_size=True,
            )

            if screenshots_dir is not None and lang in ("es", "en"):
                # Render Letter page-height viewport in print media to inspect PDF layout visually
                pctx = browser.new_context(viewport={"width": 816, "height": 1056}, device_scale_factor=2)
                ppage = pctx.new_page()
                ppage.goto(url, wait_until="networkidle")
                ppage.evaluate("() => document.fonts.ready")
                ppage.emulate_media(media="print")
                ppage.screenshot(path=str(screenshots_dir / f"print_preview_{lang}.png"), full_page=True)
                pctx.close()

        browser.close()


def normalize_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def verify_pdfs_and_sources() -> list[str]:
    errors: list[str] = []

    for lang in LANGS:
        pdf_path = REPO_ROOT / f"cv-{lang}.pdf"
        reader = PdfReader(str(pdf_path))
        page_count = len(reader.pages)
        img_count = sum(len(page.images) for page in reader.pages)
        page_texts = [page.extract_text() or "" for page in reader.pages]
        full_text = "\n".join(page_texts)
        full_norm = normalize_ws(full_text)
        full_lower = full_norm.lower()

        print(
            f"[cv-{lang}.pdf] pages={page_count} images={img_count} "
            f"chars_per_page={[len(t) for t in page_texts]} size_kb={pdf_path.stat().st_size // 1024}"
        )

        if page_count != 2:
            errors.append(f"cv-{lang}.pdf: expected exactly 2 pages, got {page_count}")

        if img_count != 0:
            errors.append(f"cv-{lang}.pdf: expected 0 embedded images for strict ATS, got {img_count}")

        for idx, t in enumerate(page_texts, start=1):
            if len(t.strip()) < 1000:
                errors.append(f"cv-{lang}.pdf page {idx}: suspiciously sparse text ({len(t.strip())} chars)")

        # Check linear ATS header order (searching sequentially from previous header)
        last_pos = -1
        upper_norm = full_norm.upper()
        for header in EXPECTED_HEADERS[lang]:
            pos = upper_norm.find(header.upper(), last_pos + 1)
            if pos == -1:
                errors.append(f"cv-{lang}.pdf: missing or out-of-order ATS header '{header}'")
            else:
                last_pos = pos

        for url in REQUIRED_URLS:
            if url.lower() not in full_lower:
                errors.append(f"cv-{lang}.pdf: missing visible URL '{url}'")

        for kw in REQUIRED_ATS_KEYWORDS:
            if kw.lower() not in full_lower:
                errors.append(f"cv-{lang}.pdf: missing ATS keyword '{kw}'")

        for bad in FORBIDDEN_GLOBAL:
            if bad in full_lower:
                errors.append(f"cv-{lang}.pdf: contains forbidden term/URL '{bad}'")

        for leak in FORBIDDEN_BY_LANG.get(lang, ()):
            if leak in full_norm:
                errors.append(f"cv-{lang}.pdf: cross-language leak '{leak}'")

    # Audit index.html (without base64 blob or comments) and README.md for privacy & clean UI rules
    for fname in ("index.html", "README.md"):
        content = (REPO_ROOT / fname).read_text(encoding="utf-8")
        cleaned = re.sub(r"data:image/[^;]+;base64,[A-Za-z0-9+/=]+", "", content)
        no_comments = re.sub(r"/\*.*?\*/|<!--.*?-->", "", cleaned, flags=re.DOTALL)
        cleaned_lower = no_comments.lower()
        for bad in FORBIDDEN_GLOBAL:
            if bad in cleaned_lower:
                errors.append(f"{fname}: contains forbidden term/URL '{bad}'")
        if re.search(r"\bats\b", no_comments, flags=re.IGNORECASE):
            errors.append(f"{fname}: exposes 'ATS' meta-label in user-facing UI/metadata")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Build & ATS-verify trilingual CVs.")
    parser.add_argument("--screenshots-dir", type=Path, default=None, help="Optional directory for visual previews.")
    args = parser.parse_args()

    server, port = start_static_server(REPO_ROOT)
    try:
        build_pdfs(port, screenshots_dir=args.screenshots_dir)
    finally:
        server.shutdown()

    errors = verify_pdfs_and_sources()
    if errors:
        print("\nATS / PRIVACY AUDIT FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("\nALL ATS & PRIVACY CHECKS PASSED (ES / EN / FR + index.html + README.md).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
