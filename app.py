"""app.py - web interface (Gradio) for CiteSure AI.

Run:   python app.py      then open the link it prints (inside Google Colab it appears below the cell).
Needs: GROQ_API_KEY (or GEMINI_API_KEY with LLM_PROVIDER=gemini). See README.md.
"""
import html

import gradio as gr
import requests

import llm
import ui_extras_2 as uix2
import verifier

VERDICT_META = {
    "Verified": {"icon": "✅", "label": "Verified", "cls": "verdict-verified"},
    "Needs human check": {"icon": "⚠️", "label": "Needs human check", "cls": "verdict-warn"},
    "Likely fabricated": {"icon": "❌", "label": "Likely fabricated", "cls": "verdict-fake"},
    "Error": {"icon": "⚠️", "label": "Error", "cls": "verdict-warn"},
}

RELEVANCE = {
    "supports": "Supports what you asked about",
    "partly": "Only partly answers what you asked about",
    "does_not_address": "Does not appear to answer what you asked about",
    "cannot_tell": "Not checked (no abstract available)",
}

EXAMPLE_Q1 = "Which papers study microplastics in Ganga river sediments?"
EXAMPLE_A1 = """Here are papers on microplastics in the Ganga:
1. Microplastic pollution in the sediment of the Ganga River, India: Occurrence, distribution, and ecological risk assessment. K. N. Singh et al., Environmental Pollution, 2021. DOI: 10.1016/j.envpol.2021.116634
2. The distribution and characterisation of microplastics in air, surface water and sediment within a major river system. I. E. Napper et al., Science of the Total Environment, 2023. DOI: 10.1016/j.scitotenv.2023.166640
3. Characteristics and spatial distribution of microplastics in the lower Ganga River water and sediment. N. Singh et al., Marine Pollution Bulletin, 2021. DOI: 10.1016/j.marpolbul.2021.111960"""

EXAMPLE_Q2 = "What is the effect of PM-KISAN direct cash transfers on small farmer incomes in India?"
EXAMPLE_A2 = """PM-KISAN has been studied in several papers:
1. Determinants of Adoption of PM-KISAN Scheme: Empirical Evidence from Jhajjar District in Haryana. P. Kumari and S. Dahiya, Journal of Rural Development, 2022. DOI: 10.25175/jrd/2022/v41/i4/166259
2. Performance of cash transfer program on farmers' livelihood: evidence from PM-KISAN scheme of India. B. Ghosh et al., Frontiers in Sustainable Food Systems, 2024. DOI: 10.3389/fsufs.2024.1478795"""

LOGO_SVG = """<svg class="cs-logo-svg" viewBox="0 0 120 92" width="104" height="80" aria-hidden="true">
  <path d="M12 22 C28 16, 48 18, 60 30 C72 18, 92 16, 108 22 L108 68 C92 63, 72 65, 60 77 C48 65, 28 63, 12 68 Z"
        fill="none" stroke="#9D9672" stroke-width="5.5" stroke-linejoin="round"/>
  <path d="M60 30 L60 77" fill="none" stroke="#9D9672" stroke-width="5" stroke-linecap="round"/>
  <path d="M22 33 C34 29, 46 31, 53 38" fill="none" stroke="#9D9672" stroke-width="3.2" stroke-linecap="round" opacity="0.8"/>
  <path d="M98 33 C86 29, 74 31, 67 38" fill="none" stroke="#9D9672" stroke-width="3.2" stroke-linecap="round" opacity="0.8"/>
  <circle cx="64" cy="52" r="16.5" fill="#FFF8F3" stroke="#B76A68" stroke-width="5.5"/>
  <path d="M57.5 52.5 L62.5 57.5 L71.5 47.5" fill="none" stroke="#B76A68" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
  <line x1="76.5" y1="64.5" x2="92" y2="80" stroke="#B76A68" stroke-width="7.5" stroke-linecap="round"/>
</svg>"""

CLAY_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Newsreader:wght@600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

:root, .dark, body, body.dark, .gradio-container, .gradio-container.dark {
  --clay-canvas: #F4E6DF;
  --clay-surface: #FFF8F4;
  --clay-surface-alt: #F9EAE3;

  --clay-out:
    0 18px 34px rgba(138, 92, 82, 0.16),
    0 6px 12px rgba(138, 92, 82, 0.10),
    inset 0 8px 14px rgba(255, 255, 255, 0.92),
    inset 0 -8px 14px rgba(226, 189, 178, 0.62);

  --clay-out-sm:
    0 8px 16px rgba(138, 92, 82, 0.14),
    inset 0 4px 8px rgba(255, 255, 255, 0.88),
    inset 0 -4px 8px rgba(226, 189, 178, 0.55);

  --clay-in:
    inset 0 6px 12px rgba(168, 122, 112, 0.22),
    inset 0 -3px 7px rgba(255, 255, 255, 0.82),
    0 1px 0 rgba(255, 255, 255, 0.85);

  --body-background-fill: #F4E6DF !important;
  --background-fill-primary: #FFF8F4 !important;
  --background-fill-secondary: #F9EAE3 !important;
  --block-background-fill: #FFF8F4 !important;
  --input-background-fill: #FDF3EE !important;
  --panel-background-fill: #FFF8F4 !important;
  --body-text-color: #382B28 !important;
  --block-label-text-color: #382B28 !important;
  --block-title-text-color: #382B28 !important;
  --border-color-primary: transparent !important;
  --color-accent: #E79796 !important;
  --color-accent-soft: #F5CEC7 !important;
  --button-primary-background-fill: #E79796 !important;
  --button-primary-background-fill-hover: #FFB284 !important;
  --button-primary-text-color: #2E211E !important;
  --button-secondary-background-fill-hover: #F5CEC7 !important;
  --table-even-background-fill: #FFF8F4 !important;
  --table-odd-background-fill: #F9EAE3 !important;
  --table-row-hover-background-fill: #F9E6E1 !important;

  --blush: #F5CEC7;
  --rose: #E79796;
  --peach: #FFC98B;
  --apricot: #FFB284;
  --sage: #C6C09C;

  --ink: #382B28;
  --muted: #695752;
  --rule: rgba(198, 192, 156, 0.7);

  --ok-bg: #E7E5CB;
  --ok-fg: #454629;
  --ok-bd: #C6C09C;

  --warn-bg: #FFE2B8;
  --warn-fg: #7A4B11;
  --warn-bd: #FFC98B;

  --fake-bg: #F8D2CC;
  --fake-fg: #843130;
  --fake-bd: #E79796;
}

html, body, gradio-app, .gradio-container, .main, .wrap {
  background:
    radial-gradient(circle at 12% 10%, rgba(245, 206, 199, 0.55) 0%, transparent 42%),
    radial-gradient(circle at 88% 18%, rgba(255, 201, 139, 0.48) 0%, transparent 40%),
    radial-gradient(circle at 82% 88%, rgba(198, 192, 156, 0.42) 0%, transparent 45%),
    var(--clay-canvas) !important;
  background-attachment: fixed !important;
  color: var(--ink) !important;
  font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

.gradio-container {
  max-width: 1080px !important;
  margin: 0 auto !important;
  padding-top: 24px !important;
  padding-bottom: 36px !important;
}

.gradio-container .column,
.gradio-container .block,
.gradio-container .html-container {
  min-width: 0 !important;
  overflow-wrap: anywhere !important;
}

.cs-header {
  position: relative;
  display: flex;
  align-items: center;
  gap: 22px;
  width: 100%;
  max-width: 1080px;
  box-sizing: border-box;
  background: linear-gradient(165deg, #FFFDFB 0%, var(--clay-surface) 58%, var(--clay-surface-alt) 100%);
  border: 2px solid rgba(255, 255, 255, 0.82);
  border-radius: 30px;
  padding: 24px 30px;
  margin: 0 auto 22px;
  box-shadow: var(--clay-out);
  overflow: hidden;
}

.cs-header::before {
  content: "";
  position: absolute;
  inset: 0 0 auto 0;
  height: 7px;
  background: linear-gradient(90deg, var(--sage) 0%, var(--peach) 52%, var(--rose) 100%);
  border-radius: 30px 30px 0 0;
}

.cs-logo-wrap {
  flex: 0 0 auto;
  display: flex;
  align-items: center;
  justify-content: center;
  width: auto;
  height: auto;
  padding: 0;
  border-radius: 0;
  background: transparent;
  border: none;
  box-shadow: none;
}

.cs-logo-svg {
  display: block;
  width: clamp(76px, 9.5vw, 104px);
  height: auto;
  filter: drop-shadow(0 8px 10px rgba(138, 92, 82, 0.22));
}

.cs-header-copy {
  min-width: 0;
}

.cs-title {
  font-family: 'Newsreader', Georgia, serif !important;
  font-size: clamp(30px, 3.8vw, 42px) !important;
  font-weight: 700 !important;
  font-style: normal !important;
  line-height: 1.12 !important;
  color: var(--ink) !important;
  margin: 0 0 6px !important;
  letter-spacing: -0.01em;
}

.cs-sub {
  margin: 0 !important;
  color: var(--muted) !important;
  font-size: 15px !important;
  line-height: 1.48 !important;
}

/* Chubby clay tabs */
.gradio-container .tab-nav {
  border-bottom: none !important;
  gap: 12px !important;
  flex-wrap: wrap !important;
  margin-bottom: 18px !important;
  padding: 4px !important;
}

.gradio-container .tab-nav button {
  font-family: 'Plus Jakarta Sans', sans-serif !important;
  font-weight: 700 !important;
  color: #54433E !important;
  background: linear-gradient(165deg, #FFFDFB 0%, #F7E8E1 100%) !important;
  border: 2px solid rgba(255, 255, 255, 0.78) !important;
  border-radius: 20px !important;
  padding: 11px 18px !important;
  box-shadow: var(--clay-out-sm) !important;
  transition: transform 0.14s ease, box-shadow 0.14s ease, color 0.14s ease !important;
}

.gradio-container .tab-nav button:hover:not(.selected) {
  transform: translateY(-2px);
  background: linear-gradient(165deg, #FFE3BD 0%, #F9EAE3 100%) !important;
  color: #382B28 !important;
}

.gradio-container .tab-nav button.selected {
  color: #5B1C1B !important;
  background: linear-gradient(165deg, #F4B9B2 0%, #E79796 100%) !important;
  border: 2px solid rgba(255, 255, 255, 0.92) !important;
  box-shadow:
    0 8px 16px rgba(132, 49, 48, 0.24),
    inset 0 4px 8px rgba(255, 255, 255, 0.65),
    inset 0 -5px 10px rgba(155, 72, 70, 0.55) !important;
}

/* Tab intro strip matching clay surface */
.cs-tab-intro {
  background: linear-gradient(165deg, #FFFDFB 0%, var(--clay-surface) 60%, var(--clay-surface-alt) 100%);
  border: 2px solid rgba(255, 255, 255, 0.82);
  border-left: 8px solid var(--apricot);
  border-radius: 22px;
  padding: 14px 20px;
  margin-bottom: 16px;
  color: var(--muted);
  font-size: 14.5px;
  line-height: 1.5;
  box-shadow: var(--clay-out-sm);
}

/* Molded clay form panel */
.cs-form-panel {
  background: linear-gradient(165deg, #FFFDFB 0%, var(--clay-surface) 60%, var(--clay-surface-alt) 100%) !important;
  border: 2px solid rgba(255, 255, 255, 0.82) !important;
  outline: none !important;
  border-radius: 28px !important;
  padding: 26px !important;
  box-shadow: var(--clay-out) !important;
  margin-bottom: 20px !important;
}

.cs-form-panel .block {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  padding: 0 !important;
  margin-bottom: 18px !important;
}

/* Puffy clay pill labels */
.cs-form-panel label span,
.cs-form-panel .block-label {
  background: linear-gradient(165deg, #FFE3BD 0%, #FFC98B 100%) !important;
  color: #382B28 !important;
  font-weight: 700 !important;
  font-size: 13px !important;
  padding: 6px 16px !important;
  border-radius: 999px !important;
  border: 2px solid rgba(255, 255, 255, 0.85) !important;
  box-shadow:
    0 5px 10px rgba(184, 134, 82, 0.18),
    inset 0 3px 6px rgba(255, 255, 255, 0.8),
    inset 0 -3px 6px rgba(224, 166, 106, 0.45) !important;
  display: inline-block !important;
  margin-bottom: 8px !important;
}

/* Recessed clay wells + dropdowns */
.cs-form-panel textarea,
.cs-form-panel input[type="text"],
.cs-form-panel .wrap-inner,
.cs-form-panel .secondary-wrap {
  background: #FDF3EE !important;
  color: var(--ink) !important;
  border: 2px solid rgba(255, 255, 255, 0.72) !important;
  border-radius: 18px !important;
  font-size: 14.5px !important;
  box-shadow: var(--clay-in) !important;
}

.cs-form-panel textarea,
.cs-form-panel input[type="text"] {
  padding: 14px 16px !important;
}

.cs-form-panel textarea:focus,
.cs-form-panel input[type="text"]:focus {
  border-color: var(--apricot) !important;
  box-shadow: var(--clay-in), 0 0 0 4px rgba(255, 178, 132, 0.32) !important;
  outline: none !important;
}

/* Dropdown option lists (overrides Gradio light-theme grey hover) */
.gradio-container .options .option:hover,
.gradio-container .options .option.selected,
.gradio-container [data-testid="dropdown-options"] div:hover,
.gradio-container ul.options li:hover {
  background: #F5CEC7 !important;
  background-color: #F5CEC7 !important;
  color: #382B28 !important;
}

/* Squishy clay primary button */
.gradio-container button.primary {
  background: linear-gradient(165deg, #F8BEB5 0%, #E79796 52%, #FFB284 100%) !important;
  color: #2E211E !important;
  border: 2px solid rgba(255, 255, 255, 0.85) !important;
  border-radius: 20px !important;
  font-weight: 700 !important;
  font-size: 15.5px !important;
  padding: 14px 22px !important;
  width: 100% !important;
  box-shadow:
    0 12px 22px rgba(183, 106, 104, 0.28),
    inset 0 6px 10px rgba(255, 255, 255, 0.65),
    inset 0 -6px 10px rgba(176, 86, 84, 0.34) !important;
  transition: transform 0.14s ease, box-shadow 0.14s ease !important;
}

.gradio-container button.primary:hover {
  transform: translateY(-2px);
  background: linear-gradient(165deg, #FFD9AE 0%, #FFB284 55%, #E79796 100%) !important;
  box-shadow:
    0 16px 26px rgba(183, 106, 104, 0.32),
    inset 0 7px 12px rgba(255, 255, 255, 0.72),
    inset 0 -6px 10px rgba(176, 86, 84, 0.30) !important;
}

.gradio-container button.primary:active {
  transform: translateY(2px) scale(0.99);
  box-shadow:
    0 4px 10px rgba(183, 106, 104, 0.22),
    inset 0 6px 12px rgba(132, 49, 48, 0.34),
    inset 0 -3px 6px rgba(255, 255, 255, 0.45) !important;
}

/* Clay secondary button (used by Evidence & Download report) & non-primary hover override */
.gradio-container button.secondary {
  background: linear-gradient(165deg, #FFFDFB 0%, #F7E8E1 100%) !important;
  color: #382B28 !important;
  border: 2px solid rgba(255, 255, 255, 0.85) !important;
  border-radius: 20px !important;
  font-weight: 700 !important;
  font-size: 15px !important;
  padding: 13px 22px !important;
  width: 100% !important;
  box-shadow: var(--clay-out-sm) !important;
  transition: transform 0.14s ease, box-shadow 0.14s ease !important;
}

.gradio-container button.secondary:hover,
.gradio-container button:not(.primary):hover {
  transform: translateY(-2px);
  background: linear-gradient(165deg, #FFE3BD 0%, #F5CEC7 100%) !important;
  background-color: #F5CEC7 !important;
  color: #382B28 !important;
  border-color: rgba(255, 255, 255, 0.9) !important;
}

/* Downloadable report box */
.cs-file-box {
  background: linear-gradient(165deg, #FFFDFB 0%, var(--clay-surface) 100%) !important;
  border: 2px dashed rgba(231, 151, 150, 0.72) !important;
  border-radius: 20px !important;
  box-shadow: var(--clay-out-sm) !important;
  color: var(--ink) !important;
  padding: 8px 12px !important;
}

/* Clay examples card */
.gradio-container .examples-table,
.gradio-container .examples-table table,
.gradio-container .examples-table .table-wrap,
.gradio-container [data-testid="examples"] table,
.gradio-container .gradio-examples table {
  background: linear-gradient(165deg, #FFFDFB 0%, var(--clay-surface) 100%) !important;
  color: var(--ink) !important;
  border: 2px solid rgba(255, 255, 255, 0.82) !important;
  border-radius: 24px !important;
  box-shadow: var(--clay-out) !important;
  overflow: hidden !important;
}

.gradio-container .examples-table tbody tr,
.gradio-container .examples-table tbody tr td,
.gradio-container .examples-table .gallery-item,
.gradio-container [data-testid="examples"] tbody tr,
.gradio-container [data-testid="examples"] tbody tr td {
  background: transparent !important;
  color: var(--ink) !important;
  border-bottom: 1px solid rgba(214, 186, 174, 0.45) !important;
}

/* Palette-matched hover states (overrides Gradio light-theme grey hover) */
.gradio-container .examples-table tbody tr:hover,
.gradio-container .examples-table tbody tr:hover td,
.gradio-container .examples-table tbody tr td:hover,
.gradio-container .examples-table .gallery-item:hover,
.gradio-container [data-testid="examples"] tbody tr:hover,
.gradio-container [data-testid="examples"] tbody tr:hover td,
.gradio-container [data-testid="examples"] button:hover,
.gradio-container .gradio-examples .table-wrap tbody tr:hover {
  background: linear-gradient(165deg, #FFE3BD 0%, #F5CEC7 100%) !important;
  background-color: #F5CEC7 !important;
  color: #382B28 !important;
}

.gradio-container .examples-table tbody tr:hover *,
.gradio-container .examples-table .gallery-item:hover *,
.gradio-container [data-testid="examples"] tbody tr:hover *,
.gradio-container [data-testid="examples"] button:hover * {
  color: #382B28 !important;
}

.cs-summary {
  background: linear-gradient(165deg, #FFFDFB 0%, var(--clay-surface) 100%);
  border: 2px solid rgba(255, 255, 255, 0.82);
  border-radius: 24px;
  padding: 18px 24px;
  margin-bottom: 16px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  box-shadow: var(--clay-out);
}

.cs-summary-total { font-family: 'Newsreader', Georgia, serif; font-size: 20px; font-weight: 700; color: var(--ink); }
.cs-badges { display: flex; flex-wrap: wrap; gap: 10px; }

.cs-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 14px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 700;
  border: 2px solid rgba(255, 255, 255, 0.78);
  box-shadow: var(--clay-out-sm);
}

.verdict-verified { background: var(--ok-bg); color: var(--ok-fg); }
.verdict-warn { background: var(--warn-bg); color: var(--warn-fg); }
.verdict-fake { background: var(--fake-bg); color: var(--fake-fg); }

.cs-card {
  background: linear-gradient(165deg, #FFFDFB 0%, var(--clay-surface) 60%, var(--clay-surface-alt) 100%);
  border: 2px solid rgba(255, 255, 255, 0.82);
  border-left: 8px solid var(--sage);
  border-radius: 26px;
  padding: 20px 24px;
  margin-bottom: 16px;
  box-shadow: var(--clay-out);
}

.cs-card-top {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 10px;
  padding-bottom: 10px;
  border-bottom: 2px dashed var(--rule);
}

.cs-index { font-size: 12px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); }
.cs-card-title { font-family: 'Newsreader', Georgia, serif; font-size: 19px; font-weight: 600; line-height: 1.3; color: var(--ink); margin: 0 0 10px; }
.cs-rows { display: grid; gap: 6px; font-size: 14px; line-height: 1.48; }
.cs-label { font-weight: 700; color: var(--muted); margin-right: 4px; }

.cs-quote {
  margin-top: 14px;
  padding: 14px 18px;
  background: #F9E6E1;
  border: 2px solid rgba(255, 255, 255, 0.72);
  border-left: 6px solid var(--rose);
  border-radius: 0 18px 18px 0;
  font-size: 14px;
  color: var(--ink);
  box-shadow: var(--clay-in);
}

.cs-link { color: #843130; font-weight: 600; text-decoration: underline; word-break: break-all; }

.cs-notice, .cs-grounded {
  background: linear-gradient(165deg, #FFFDFB 0%, var(--clay-surface) 100%);
  border: 2px solid rgba(255, 255, 255, 0.82);
  border-radius: 24px;
  padding: 20px 24px;
  color: var(--ink);
  font-size: 14.5px;
  box-shadow: var(--clay-out);
}

.cs-grounded h3 { font-family: 'Newsreader', Georgia, serif; font-size: 20px; margin: 0 0 10px; }
.cs-grounded ol { padding-left: 20px; margin: 8px 0 14px; }
.cs-grounded li { margin-bottom: 8px; line-height: 1.48; }

.cs-evidence-pre {
  margin: 0;
  padding: 16px 18px;
  background: #FDF3EE;
  border: 2px solid rgba(255, 255, 255, 0.72);
  border-radius: 18px;
  box-shadow: var(--clay-in);
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-size: 13.5px;
  line-height: 1.55;
  color: var(--ink);
  white-space: pre-wrap;
  overflow-x: auto;
}

.cs-footer {
  margin-top: 18px;
  padding: 14px 20px;
  background: linear-gradient(165deg, #FFFDFB 0%, #F7EAE4 100%);
  border: 2px solid rgba(255, 255, 255, 0.78);
  border-radius: 18px;
  color: var(--muted);
  font-size: 13px;
  text-align: center;
  box-shadow: var(--clay-out-sm);
}

@media (max-width: 640px) {
  .cs-header { flex-direction: column; align-items: flex-start; gap: 12px; padding: 20px; }
}
"""

HEAD_STYLE = f"<style>{CLAY_CSS}</style>"

DISCLAIMER_HTML = (
    '<div class="cs-footer">'
    "This tool helps you check; it is not a final judgement. "
    "Journals missing from the databases appear as 'check manually'."
    "</div>"
)


def _esc(val):
    return html.escape(str(val or ""))


def _verdict_badge(verdict):
    meta = VERDICT_META.get(
        verdict, {"icon": "•", "label": verdict or "Unknown", "cls": "verdict-warn"}
    )
    return (
        f'<span class="cs-badge {meta["cls"]}">'
        f'{_esc(meta["icon"])} {_esc(meta["label"])}</span>'
    )


def _render_notice(message, is_error=False):
    border = "border-left: 8px solid var(--fake-fg);" if is_error else ""
    return f'<div class="cs-notice" style="{border}">{_esc(message)}</div>'


def render(results):
    if not results:
        return _render_notice(
            "No citations were found in that text. Paste an answer that includes its references."
        )

    counts = {}
    for r in results:
        v = r["verdict"]
        counts[v] = counts.get(v, 0) + 1

    badges_html = "".join(
        f'<span class="cs-badge {VERDICT_META.get(k, {"cls": "verdict-warn"})["cls"]}">'
        f'{_esc(VERDICT_META.get(k, {"icon": "•"})["icon"])} {v} {_esc(k)}</span>'
        for k, v in counts.items()
    )

    parts = [
        '<div class="cs-summary">',
        f'<div class="cs-summary-total">{len(results)} citation(s) checked</div>',
        f'<div class="cs-badges">{badges_html}</div>',
        "</div>",
    ]

    for i, r in enumerate(results, 1):
        rows = []
        if r.get("problems"):
            rows.append(
                f'<div class="cs-row"><span class="cs-label">Why:</span> '
                f'{_esc("; ".join(r["problems"]))}</div>'
            )

        rec = r.get("rec")
        if rec:
            rows.append(
                f'<div class="cs-row"><span class="cs-label">Official record ({_esc(rec["source"])}):</span> '
                f'{_esc(rec["title"])} ({_esc(rec["year"])}, {_esc(rec["journal"])})</div>'
            )

        if r.get("fix"):
            doi = _esc(r["fix"])
            link = f"https://doi.org/{doi}"
            if r.get("doi_rec"):
                rows.append(
                    f'<div class="cs-row"><span class="cs-label">The DOI you gave opens:</span> '
                    f'{_esc(r["doi_rec"]["title"])}</div>'
                )
                rows.append(
                    f'<div class="cs-row"><span class="cs-label">A paper with your title exists, DOI:</span> '
                    f'<a class="cs-link" href="{link}" target="_blank" rel="noopener">{doi}</a></div>'
                )
            else:
                rows.append(
                    f'<div class="cs-row"><span class="cs-label">Corrected DOI:</span> '
                    f'<a class="cs-link" href="{link}" target="_blank" rel="noopener">{doi}</a></div>'
                )

        if r["label"] != "cannot_tell" or r.get("note"):
            rel_text = RELEVANCE.get(r["label"], r["label"])
            reason = f". {r['reason']}" if r.get("reason") else ""
            rows.append(
                f'<div class="cs-row"><span class="cs-label">Does it answer your question?</span> '
                f'{_esc(rel_text + reason)}</div>'
            )
        else:
            rows.append(
                '<div class="cs-row"><span class="cs-label">Does it answer your question?</span> '
                "Not checked (no abstract available)</div>"
            )

        if r.get("note"):
            rows.append(f'<div class="cs-row">{_esc(r["note"])}</div>')

        quote_html = ""
        if r.get("explanation"):
            quote_html = f'<div class="cs-quote">{_esc(r["explanation"])}</div>'

        parts.append(
            '<article class="cs-card">'
            '<div class="cs-card-top">'
            f'<span class="cs-index">Reference #{i}</span>'
            f'{_verdict_badge(r["verdict"])}'
            "</div>"
            f'<h3 class="cs-card-title">{_esc(r["title"])}</h3>'
            f'<div class="cs-rows">{"".join(rows)}</div>'
            f"{quote_html}"
            "</article>"
        )

    parts.append(DISCLAIMER_HTML)
    return "\n".join(parts)


def check(question, answer):
    q_clean = (question or "").strip()
    if not (answer or "").strip():
        return _render_notice("Paste a chatbot answer that includes references."), "", []
    try:
        results = verifier.verify_answer(q_clean, answer)
        return render(results), q_clean, results
    except llm.LLMError as e:
        return _render_notice(f"⚠️ {e}", is_error=True), "", []
    except requests.RequestException:
        return (
            _render_notice(
                "⚠️ Could not reach the scholarly databases. Please try again in a minute.",
                is_error=True,
            ),
            "",
            [],
        )


def fix(question):
    if not (question or "").strip():
        return _render_notice("Type a question first.")
    try:
        g = verifier.grounded_answer(question.strip())
    except llm.LLMError as e:
        return _render_notice(f"⚠️ {e}", is_error=True)
    except requests.RequestException:
        return _render_notice(
            "⚠️ Could not reach the scholarly databases. Please try again in a minute.",
            is_error=True,
        )

    parts = [
        '<div class="cs-grounded">',
        "<h3>Answer using only papers retrieved from the database</h3>",
        f"<p>{_esc(g['answer']).replace(chr(10), '<br>')}</p>",
    ]
    if g.get("sources"):
        parts.append("<h3>Sources</h3><ol>")
        for s in g["sources"]:
            link = html.escape(str(s["link"]), quote=True)
            parts.append(
                f"<li><strong>{_esc(s['title'])}</strong> "
                f"({_esc(s['year'])}, {_esc(s['journal'])}) — "
                f'<a class="cs-link" href="{link}" target="_blank" rel="noopener">DOI link</a></li>'
            )
        parts.append("</ol>")
        parts.append(
            '<div class="cs-quote">Every source above is a real record from the database, '
            "so the chatbot cannot cite a paper that does not exist. "
            "Check that each source truly supports the sentence it is attached to.</div>"
        )
    parts.append("</div>")
    parts.append(DISCLAIMER_HTML)
    return "\n".join(parts)


with gr.Blocks(title="CiteSure AI", theme=gr.themes.Base(), head=HEAD_STYLE) as demo:
    gr.HTML(
        '<header class="cs-header">'
        f'<div class="cs-logo-wrap">{LOGO_SVG}</div>'
        '<div class="cs-header-copy">'
        '<h1 class="cs-title">CiteSure AI</h1>'
        '<p class="cs-sub">'
        "Don't cite what you haven't checked. CiteSure catches fake and mixed-up references in AI answers. "
        "Scholarly databases decide what exists; AI only reads and explains."
        "</p>"
        "</div>"
        "</header>"
    )

    with gr.Tabs():
        with gr.Tab("Check a chatbot answer"):
            gr.HTML(
                '<div class="cs-tab-intro">'
                "Paste your question and the chatbot's full reply, references included. "
                "Each citation gets a verdict and the reason for it, plus a corrected DOI when one is found."
                "</div>"
            )
            with gr.Column(elem_classes=["cs-form-panel"]):
                q = gr.Textbox(
                    label="Your question",
                    placeholder="What did you ask the chatbot?",
                )
                a = gr.Textbox(
                    label="Chatbot answer (with its references)",
                    lines=8,
                    placeholder="Paste the chatbot's answer and numbered/DOI references here...",
                )
                btn = gr.Button("Check citations", variant="primary")
            gr.Examples(
                examples=[[EXAMPLE_Q1, EXAMPLE_A1], [EXAMPLE_Q2, EXAMPLE_A2]],
                inputs=[q, a],
                label="Try an example",
            )
            out = gr.HTML(
                value=_render_notice(
                    "Run a check (or click an example) to see the summary and per-reference cards."
                )
            )

            last_question = gr.State("")
            last_results = gr.State([])
            with gr.Row():
                report_btn = gr.Button("Download report", variant="secondary")
            report_file = gr.File(
                label="Saved report (.pdf) — verdicts + corrected reference list",
                elem_classes=["cs-file-box"],
            )

            btn.click(
                fn=lambda: (
                    _render_notice("Checking citations against Crossref, OpenAlex, PubMed & DOAJ…"),
                    "",
                    [],
                    None,
                ),
                outputs=[out, last_question, last_results, report_file],
            ).then(check, [q, a], [out, last_question, last_results])

            report_btn.click(
                fn=uix2.build_report_file,
                inputs=[last_question, last_results],
                outputs=report_file,
            )

        with gr.Tab("Answer from real papers"):
            gr.HTML(
                '<div class="cs-tab-intro">'
                "Type a question. Papers are retrieved from OpenAlex, then the AI answers using only their "
                "titles and abstracts."
                "</div>"
            )
            with gr.Column(elem_classes=["cs-form-panel"]):
                q2 = gr.Textbox(
                    label="Your question",
                    placeholder="e.g. effect of UPI on street vendor income in India",
                )
                btn2 = gr.Button("Answer using retrieved papers only", variant="primary")
            out2 = gr.HTML(
                value=_render_notice(
                    "Ask a question to generate an answer grounded in retrieved database records."
                )
            )
            btn2.click(
                fn=lambda: _render_notice("Retrieving papers and drafting a grounded answer…"),
                outputs=out2,
            ).then(fix, q2, out2)

        if __name__ == "__main__":
            import ui_extras
            ui_extras.add_tabs()

if __name__ == "__main__":
    demo.launch()