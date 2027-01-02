"""ui_extras_2.py - Single combined downloadable PDF report + CiteSure AI palette CSS.

Requires: pip install fpdf2

Matches the CiteSure AI palette:
  Blush   #F5CEC7 | Rose #E79796 | Apricot #FFC98B | Peach #FFB284
  Sage    #C6C09C | Ink  #382B28 | Muted   #695752
"""
import os
import tempfile
import unicodedata
from datetime import datetime, timezone

from fpdf import FPDF

# ---------- Palette-matched Claymorphism CSS ----------
CLAY_CSS = """
:root {
    --cs-blush: #F5CEC7;
    --cs-rose: #E79796;
    --cs-rose-dark: #C96F6E;
    --cs-apricot: #FFC98B;
    --cs-peach: #FFB284;
    --cs-sage: #C6C09C;
    --cs-ink: #382B28;
    --cs-muted: #695752;
    --cs-surface: #FDF4F2;
    --cs-shadow-dark: rgba(56, 43, 40, 0.14);
    --cs-shadow-light: rgba(255, 255, 255, 0.85);
}

.gradio-container {
    background: linear-gradient(145deg, #FBF0ED 0%, var(--cs-blush) 55%, #F8DFD4 100%) !important;
    color: var(--cs-ink) !important;
}

.cs-download-btn {
    background: linear-gradient(135deg, var(--cs-rose) 0%, var(--cs-peach) 100%) !important;
    color: var(--cs-ink) !important;
    border: none !important;
    border-radius: 16px !important;
    font-weight: 700 !important;
    box-shadow: 5px 5px 12px var(--cs-shadow-dark),
                -3px -3px 8px var(--cs-shadow-light) !important;
    transition: transform 0.12s ease, background 0.2s ease !important;
}

.cs-download-btn:hover {
    background: linear-gradient(135deg, var(--cs-rose-dark) 0%, var(--cs-rose) 100%) !important;
    color: #FFFFFF !important;
    transform: translateY(-1px) !important;
}

.cs-file-box {
    background: var(--cs-surface) !important;
    border: 1.5px dashed var(--cs-rose) !important;
    border-radius: 16px !important;
    color: var(--cs-ink) !important;
}
"""

RELEVANCE_TEXT = {
    "supports": "Supports what you asked about",
    "partly": "Only partly answers what you asked about",
    "does_not_address": "Does not appear to answer what you asked about",
    "cannot_tell": "Not checked (no abstract available)",
}

# RGB colors matching the CiteSure AI palette
INK = (56, 43, 40)         # #382B28
MUTED = (105, 87, 82)      # #695752
BLUSH = (245, 206, 199)    # #F5CEC7
SURFACE = (253, 244, 242)  # #FDF4F2
ROSE = (231, 151, 150)     # #E79796
LINK_RED = (132, 49, 48)   # #843130
SAGE = (198, 192, 156)     # #C6C09C
APRICOT = (255, 201, 139)  # #FFC98B
OK_BG = (231, 229, 203)
OK_FG = (69, 70, 41)
WARN_BG = (255, 226, 184)
WARN_FG = (122, 75, 17)
FAKE_BG = (248, 210, 204)
FAKE_FG = (132, 49, 48)


def _safe(text):
    """Make text safe for FPDF's built-in Helvetica font (no crashes on smart quotes/em-dashes)."""
    s = str(text or "")
    replacements = {
        "\u2014": "-", "\u2013": "-", "\u2018": "'", "\u2019": "'",
        "\u201c": '"', "\u201d": '"', "\u2026": "...", "\u00a0": " ",
        "\u2022": "-",
    }
    for bad, good in replacements.items():
        s = s.replace(bad, good)
    s = unicodedata.normalize("NFKD", s).encode("latin-1", "replace").decode("latin-1")
    return s.strip()


def _verdict_colors(verdict):
    if verdict == "Verified":
        return OK_BG, OK_FG
    if verdict == "Likely fabricated":
        return FAKE_BG, FAKE_FG
    return WARN_BG, WARN_FG


def _write_labeled_line(pdf, content_w, label, text, h=4.8, text_color=INK):
    """Write a bold label followed by wrapped text, always anchored to the left margin."""
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "B", 9.0)
    pdf.set_text_color(*MUTED)
    pdf.write(h, f"{label} ")
    pdf.set_font("Helvetica", "", 9.0)
    pdf.set_text_color(*text_color)
    pdf.write(h, _safe(text))
    pdf.ln(h + 0.6)
    pdf.set_x(pdf.l_margin)


def _write_link_line(pdf, label, url, h=4.8, label_color=MUTED):
    """Write a bold label followed by a clickable underlined DOI link."""
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "B", 9.0)
    pdf.set_text_color(*label_color)
    pdf.write(h, f"{label} ")
    pdf.set_font("Helvetica", "U", 9.0)
    pdf.set_text_color(*LINK_RED)
    pdf.write(h, url, link=url)
    pdf.ln(h + 0.6)
    pdf.set_x(pdf.l_margin)


class _CiteSurePDF(FPDF):
    def header(self):
        # Top gradient-style accent strip
        self.set_fill_color(*SAGE)
        self.rect(0, 0, 70, 4, "F")
        self.set_fill_color(*APRICOT)
        self.rect(70, 0, 70, 4, "F")
        self.set_fill_color(*ROSE)
        self.rect(140, 0, 70, 4, "F")
        self.set_y(10)

    def footer(self):
        self.set_y(-12)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(*MUTED)
        self.cell(
            0, 6,
            f"CiteSure AI Report  |  Page {self.page_no()}/{{nb}}",
            align="C",
        )


def build_report_file(question, results):
    """Build ONE downloadable PDF report containing:
    1. Each checked reference with its verdict, why flagged, official record, relevance, explanation, and clickable DOI
    2. A corrected reference list using database details, marking uncertain ones [check manually]
    """
    if not results:
        return None

    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    total = len(results)
    verified = sum(1 for r in results if r.get("verdict") == "Verified")
    needs_check = sum(1 for r in results if r.get("verdict") == "Needs human check")
    fabricated = sum(1 for r in results if r.get("verdict") == "Likely fabricated")

    pdf = _CiteSurePDF(orientation="P", unit="mm", format="A4")
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=16)
    pdf.set_margins(15, 14, 15)
    pdf.add_page()
    content_w = pdf.w - pdf.l_margin - pdf.r_margin

    # Title banner
    pdf.set_fill_color(*SURFACE)
    pdf.set_draw_color(*ROSE)
    pdf.set_line_width(0.4)
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(*INK)
    pdf.cell(content_w, 11, "CiteSure AI - Citation Check Report", ln=True, fill=True, border="B")
    pdf.ln(1)

    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(*MUTED)
    pdf.cell(content_w, 5, f"Generated: {timestamp}", ln=True)
    pdf.ln(2)

    # Question
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(*INK)
    pdf.cell(content_w, 5, "Student's question:", ln=True)
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(*MUTED)
    pdf.multi_cell(content_w, 5, _safe(question or "(not provided)"))
    pdf.set_x(pdf.l_margin)
    pdf.ln(3)

    # Summary strip
    box_w = (content_w - 9) / 4
    stats = [
        ("Total", str(total), BLUSH, INK),
        ("Verified", str(verified), OK_BG, OK_FG),
        ("Needs check", str(needs_check), WARN_BG, WARN_FG),
        ("Fabricated", str(fabricated), FAKE_BG, FAKE_FG),
    ]
    start_x = pdf.l_margin
    y = pdf.get_y()
    for idx, (label, num, bg, fg) in enumerate(stats):
        x = start_x + idx * (box_w + 3)
        pdf.set_fill_color(*bg)
        pdf.rect(x, y, box_w, 15, "F")
        pdf.set_xy(x, y + 2)
        pdf.set_font("Helvetica", "B", 13)
        pdf.set_text_color(*fg)
        pdf.cell(box_w, 6, num, align="C", ln=False)
        pdf.set_xy(x, y + 8.5)
        pdf.set_font("Helvetica", "", 8)
        pdf.cell(box_w, 4.5, label, align="C", ln=False)
    pdf.set_xy(pdf.l_margin, y + 20)

    # Section 1: Detailed Verdicts
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(*INK)
    pdf.cell(content_w, 7, "1. Detailed Verdicts", ln=True)
    pdf.set_draw_color(*SAGE)
    pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
    pdf.ln(3)

    for i, r in enumerate(results, 1):
        verdict = r.get("verdict") or "Needs human check"
        bg, fg = _verdict_colors(verdict)
        title = _safe(r.get("title") or "(no title)")

        if pdf.get_y() > 235:
            pdf.add_page()

        # Reference header + verdict pill
        pdf.set_x(pdf.l_margin)
        pdf.set_fill_color(*bg)
        pdf.set_text_color(*fg)
        pdf.set_font("Helvetica", "B", 9)
        pdf.cell(content_w, 6.5, f"  #{i}  |  {_safe(verdict).upper()}", ln=True, fill=True)
        pdf.ln(1)

        # Title
        pdf.set_x(pdf.l_margin)
        pdf.set_text_color(*INK)
        pdf.set_font("Helvetica", "B", 10.5)
        pdf.multi_cell(content_w, 5.2, title)
        pdf.set_x(pdf.l_margin)
        pdf.ln(0.8)

        # Why flagged
        problems = r.get("problems") or []
        if problems:
            _write_labeled_line(pdf, content_w, "Why flagged:", "; ".join(problems))
        elif verdict == "Verified":
            _write_labeled_line(
                pdf, content_w, "Why flagged:",
                "No issues found - matches the official database record.",
                text_color=OK_FG,
            )

        # Official record
        rec = r.get("rec") or {}
        if rec:
            rec_src = _safe(rec.get("source") or "Database")
            rec_title = _safe(rec.get("title") or "")
            rec_year = _safe(rec.get("year") or "n.d.")
            rec_journal = _safe(rec.get("journal") or "unknown journal")
            _write_labeled_line(
                pdf, content_w,
                f"Official record ({rec_src}):",
                f"{rec_title} ({rec_year}, {rec_journal})",
            )

        # Wrong DOI details if title matched a different paper
        if r.get("doi_rec"):
            _write_labeled_line(
                pdf, content_w,
                "The DOI you gave opens:",
                r["doi_rec"].get("title") or "",
            )

        # Clickable DOI link(s)
        if r.get("fix"):
            fix_url = f"https://doi.org/{_safe(r['fix'])}"
            _write_link_line(pdf, "Corrected DOI:", fix_url, label_color=LINK_RED)
        elif rec.get("doi") and verdict == "Verified":
            ok_url = f"https://doi.org/{_safe(rec['doi'])}"
            _write_link_line(pdf, "Verified DOI:", ok_url, label_color=OK_FG)
        elif verdict != "Verified":
            _write_labeled_line(
                pdf, content_w,
                "Corrected DOI:",
                "None confirmed - check manually",
                text_color=WARN_FG,
            )

        # Does it answer the student's question?
        rel_key = r.get("label") or "cannot_tell"
        rel_line = RELEVANCE_TEXT.get(rel_key, _safe(rel_key))
        if r.get("reason"):
            rel_line = f"{rel_line}. {_safe(r['reason'])}"
        _write_labeled_line(pdf, content_w, "Does it answer your question?", rel_line)

        # Optional note
        if r.get("note"):
            _write_labeled_line(pdf, content_w, "Note:", r["note"], text_color=MUTED)

        # Plain-language explanation
        if r.get("explanation"):
            pdf.set_x(pdf.l_margin)
            pdf.set_font("Helvetica", "I", 8.8)
            pdf.set_text_color(*MUTED)
            pdf.multi_cell(content_w, 4.6, f"Summary: {_safe(r['explanation'])}")
            pdf.set_x(pdf.l_margin)

        # Subtle divider between cards
        pdf.ln(1.5)
        pdf.set_draw_color(*BLUSH)
        pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
        pdf.ln(3)

    # Section 2: Corrected Reference List
    if pdf.get_y() > 230:
        pdf.add_page()
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(*INK)
    pdf.cell(content_w, 7, "2. Corrected Reference List", ln=True)
    pdf.set_draw_color(*SAGE)
    pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
    pdf.ln(2)

    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "I", 8.8)
    pdf.set_text_color(*MUTED)
    pdf.multi_cell(
        content_w, 4.5,
        "Built from official database records (Crossref, OpenAlex, PubMed, DOAJ). "
        "Anything uncertain is marked [check manually] - do not cite it without checking the journal's website.",
    )
    pdf.set_x(pdf.l_margin)
    pdf.ln(2)

    for i, r in enumerate(results, 1):
        verdict = r.get("verdict") or ""
        rec = r.get("rec") or {}
        has_confirmed = (
            verdict == "Verified"
            or (verdict == "Needs human check" and bool(r.get("fix")) and bool(rec))
        )

        pdf.set_x(pdf.l_margin)
        if has_confirmed and rec:
            author = _safe(rec.get("author") or r.get("author") or "Unknown author")
            year = _safe(rec.get("year") or r.get("year") or "n.d.")
            title = _safe(rec.get("title") or r.get("title") or "Untitled")
            journal = _safe(rec.get("journal") or r.get("journal") or "")
            doi = _safe(r.get("fix") or rec.get("doi") or r.get("doi") or "")
            j_part = f" {journal}." if journal else ""
            tag = "[Corrected DOI]" if r.get("fix") else "[Verified]"

            pdf.set_font("Helvetica", "", 9.2)
            pdf.set_text_color(*INK)
            pdf.write(5, f"{i}. {tag} {author} ({year}). {title}.{j_part} ")
            if doi:
                doi_url = f"https://doi.org/{doi}"
                pdf.set_font("Helvetica", "U", 9.2)
                pdf.set_text_color(*LINK_RED)
                pdf.write(5, doi_url, link=doi_url)
            pdf.ln(6.2)
        else:
            author = _safe(r.get("author") or "Unknown author")
            year = _safe(r.get("year") or "n.d.")
            title = _safe(r.get("title") or "Untitled")
            journal = _safe(r.get("journal") or "")
            given_doi = _safe(r.get("doi") or "")
            j_part = f" {journal}." if journal else ""
            doi_part = f" (given DOI: {given_doi})" if given_doi else ""

            pdf.set_font("Helvetica", "", 9.2)
            pdf.set_text_color(*WARN_FG)
            pdf.multi_cell(
                content_w, 5,
                f"{i}. [check manually] {author} ({year}). {title}.{j_part}{doi_part}",
            )
            pdf.ln(1.2)
        pdf.set_x(pdf.l_margin)

    pdf.ln(2.5)
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "I", 8.2)
    pdf.set_text_color(*MUTED)
    pdf.multi_cell(
        content_w, 4.2,
        "Note: Existence, metadata, and corrected DOIs come from Crossref, OpenAlex, PubMed, and DOAJ. "
        "This report helps you check; it is not a final judgement.",
    )

    fd, path = tempfile.mkstemp(prefix="citesure_report_", suffix=".pdf")
    os.close(fd)
    pdf.output(path)
    return path