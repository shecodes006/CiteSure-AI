#----glass morphism--(670line)-------------------------------------------------------------------------------
# """app.py - web interface (Gradio) for CiteSure AI.

# Run:   python app.py      then open the link it prints (inside Google Colab it appears below the cell).
# Needs: GROQ_API_KEY (or GEMINI_API_KEY with LLM_PROVIDER=gemini). See README.md.
# """
# import html

# import gradio as gr
# import requests

# import llm
# import verifier

# VERDICT_META = {
#     "Verified": {"icon": "✅", "label": "Verified", "cls": "verdict-verified"},
#     "Needs human check": {"icon": "⚠️", "label": "Needs human check", "cls": "verdict-warn"},
#     "Likely fabricated": {"icon": "❌", "label": "Likely fabricated", "cls": "verdict-fake"},
#     "Error": {"icon": "⚠️", "label": "Error", "cls": "verdict-warn"},
# }

# RELEVANCE = {
#     "supports": "Supports what you asked about",
#     "partly": "Only partly answers what you asked about",
#     "does_not_address": "Does not appear to answer what you asked about",
#     "cannot_tell": "Not checked (no abstract available)",
# }

# EXAMPLE_Q1 = "Which papers study microplastics in Ganga river sediments?"
# EXAMPLE_A1 = """Here are papers on microplastics in the Ganga:
# 1. Microplastic pollution in the sediment of the Ganga River, India: Occurrence, distribution, and ecological risk assessment. K. N. Singh et al., Environmental Pollution, 2021. DOI: 10.1016/j.envpol.2021.116634
# 2. The distribution and characterisation of microplastics in air, surface water and sediment within a major river system. I. E. Napper et al., Science of the Total Environment, 2023. DOI: 10.1016/j.scitotenv.2023.166640
# 3. Characteristics and spatial distribution of microplastics in the lower Ganga River water and sediment. N. Singh et al., Marine Pollution Bulletin, 2021. DOI: 10.1016/j.marpolbul.2021.111960"""

# EXAMPLE_Q2 = "What is the effect of PM-KISAN direct cash transfers on small farmer incomes in India?"
# EXAMPLE_A2 = """PM-KISAN has been studied in several papers:
# 1. Determinants of Adoption of PM-KISAN Scheme: Empirical Evidence from Jhajjar District in Haryana. P. Kumari and S. Dahiya, Journal of Rural Development, 2022. DOI: 10.25175/jrd/2022/v41/i4/166259
# 2. Performance of cash transfer program on farmers' livelihood: evidence from PM-KISAN scheme of India. B. Ghosh et al., Frontiers in Sustainable Food Systems, 2024. DOI: 10.3389/fsufs.2024.1478795"""

# LOGO_SVG = """<svg class="cs-logo-svg" viewBox="0 0 120 92" width="104" height="80" aria-hidden="true">
#   <path d="M12 22 C28 16, 48 18, 60 30 C72 18, 92 16, 108 22 L108 68 C92 63, 72 65, 60 77 C48 65, 28 63, 12 68 Z"
#         fill="none" stroke="#9D9672" stroke-width="5.5" stroke-linejoin="round"/>
#   <path d="M60 30 L60 77" fill="none" stroke="#9D9672" stroke-width="5" stroke-linecap="round"/>
#   <path d="M22 33 C34 29, 46 31, 53 38" fill="none" stroke="#9D9672" stroke-width="3.2" stroke-linecap="round" opacity="0.8"/>
#   <path d="M98 33 C86 29, 74 31, 67 38" fill="none" stroke="#9D9672" stroke-width="3.2" stroke-linecap="round" opacity="0.8"/>
#   <circle cx="64" cy="52" r="16.5" fill="rgba(255, 248, 242, 0.72)" stroke="#B76A68" stroke-width="5.5"/>
#   <path d="M57.5 52.5 L62.5 57.5 L71.5 47.5" fill="none" stroke="#B76A68" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
#   <line x1="76.5" y1="64.5" x2="92" y2="80" stroke="#B76A68" stroke-width="7.5" stroke-linecap="round"/>
# </svg>"""

# GLASS_CSS = """
# @import url('https://fonts.googleapis.com/css2?family=Newsreader:wght@600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

# :root, .dark, body, body.dark, .gradio-container, .gradio-container.dark {
#   --body-background-fill: transparent !important;
#   --background-fill-primary: rgba(255, 249, 244, 0.58) !important;
#   --background-fill-secondary: rgba(245, 206, 199, 0.42) !important;
#   --block-background-fill: rgba(255, 249, 244, 0.58) !important;
#   --input-background-fill: rgba(255, 251, 247, 0.74) !important;
#   --panel-background-fill: rgba(255, 249, 244, 0.58) !important;
#   --body-text-color: #382B28 !important;
#   --block-label-text-color: #382B28 !important;
#   --block-title-text-color: #382B28 !important;
#   --border-color-primary: rgba(255, 255, 255, 0.82) !important;
#   --color-accent: #E79796 !important;
#   --button-primary-background-fill: #E79796 !important;
#   --button-primary-background-fill-hover: #FFB284 !important;
#   --button-primary-text-color: #2E211E !important;
#   --table-even-background-fill: rgba(255, 250, 246, 0.65) !important;
#   --table-odd-background-fill: rgba(245, 206, 199, 0.36) !important;

#   --blush: #F5CEC7;
#   --rose: #E79796;
#   --peach: #FFC98B;
#   --apricot: #FFB284;
#   --sage: #C6C09C;

#   --glass-bg: rgba(255, 249, 244, 0.58);
#   --glass-bg-strong: rgba(255, 251, 247, 0.76);
#   --glass-border: rgba(255, 255, 255, 0.84);
#   --glass-shadow: 0 12px 32px rgba(124, 84, 74, 0.14), inset 0 1px 0 rgba(255, 255, 255, 0.85);
#   --ink: #382B28;
#   --muted: #695752;
#   --rule: rgba(198, 192, 156, 0.55);

#   --ok-bg: rgba(226, 224, 198, 0.82);
#   --ok-fg: #454629;
#   --ok-bd: rgba(198, 192, 156, 0.95);

#   --warn-bg: rgba(255, 226, 184, 0.84);
#   --warn-fg: #7A4B11;
#   --warn-bd: rgba(255, 201, 139, 0.95);

#   --fake-bg: rgba(245, 206, 199, 0.86);
#   --fake-fg: #843130;
#   --fake-bd: rgba(231, 151, 150, 0.95);
# }

# html, body, gradio-app, .gradio-container, .main, .wrap {
#   background:
#     radial-gradient(circle at 8% 14%, rgba(245, 206, 199, 0.92) 0%, transparent 46%),
#     radial-gradient(circle at 68% 10%, rgba(255, 201, 139, 0.88) 0%, transparent 44%),
#     radial-gradient(circle at 88% 72%, rgba(198, 192, 156, 0.86) 0%, transparent 48%),
#     radial-gradient(circle at 22% 88%, rgba(255, 178, 132, 0.82) 0%, transparent 48%),
#     linear-gradient(135deg, #F5CEC7 0%, #FFF3EA 42%, #FFC98B 76%, #C6C09C 100%) !important;
#   background-attachment: fixed !important;
#   color: var(--ink) !important;
#   font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
# }

# .gradio-container {
#   max-width: 1080px !important;
#   margin: 0 auto !important;
#   padding-top: 18px !important;
#   padding-bottom: 28px !important;
# }

# .gradio-container .column,
# .gradio-container .block,
# .gradio-container .html-container {
#   min-width: 0 !important;
#   overflow-wrap: anywhere !important;
# }

# .cs-header {
#   position: relative;
#   display: flex;
#   align-items: center;
#   gap: 20px;
#   width: 100%;
#   max-width: 1080px;
#   box-sizing: border-box;
#   background: var(--glass-bg);
#   backdrop-filter: blur(18px) saturate(145%);
#   -webkit-backdrop-filter: blur(18px) saturate(145%);
#   border: 1.5px solid var(--glass-border);
#   border-radius: 20px;
#   padding: 22px 26px;
#   margin: 0 auto 16px;
#   box-shadow: var(--glass-shadow);
#   overflow: hidden;
# }

# .cs-header::before {
#   content: "";
#   position: absolute;
#   inset: 0 0 auto 0;
#   height: 4px;
#   background: linear-gradient(90deg, var(--sage) 0%, var(--peach) 52%, var(--rose) 100%);
#   opacity: 0.9;
# }

# .cs-logo-wrap {
#   flex: 0 0 auto;
#   display: flex;
#   align-items: center;
#   justify-content: center;
#   width: auto;
#   height: auto;
#   padding: 0;
#   border-radius: 0;
#   background: transparent;
#   border: none;
#   box-shadow: none;
# }

# .cs-logo-svg {
#   display: block;
#   width: clamp(76px, 9.5vw, 104px);
#   height: auto;
#   filter: drop-shadow(0 3px 8px rgba(132, 49, 48, 0.14));
# }

# .cs-header-copy {
#   min-width: 0;
# }

# .cs-title {
#   font-family: 'Newsreader', Georgia, serif !important;
#   font-size: clamp(30px, 3.8vw, 42px) !important;
#   font-weight: 700 !important;
#   font-style: normal !important;
#   line-height: 1.12 !important;
#   color: var(--ink) !important;
#   margin: 0 0 6px !important;
#   letter-spacing: -0.01em;
# }

# .cs-sub {
#   margin: 0 !important;
#   color: var(--muted) !important;
#   font-size: 15px !important;
#   line-height: 1.48 !important;
# }

# .gradio-container .tab-nav {
#   border-bottom: 1.5px solid rgba(255, 255, 255, 0.65) !important;
#   gap: 8px !important;
#   margin-bottom: 14px !important;
# }

# .gradio-container .tab-nav button {
#   font-family: 'Plus Jakarta Sans', sans-serif !important;
#   font-weight: 600 !important;
#   color: var(--muted) !important;
#   background: rgba(255, 249, 244, 0.38) !important;
#   backdrop-filter: blur(10px) !important;
#   border: 1px solid rgba(255, 255, 255, 0.55) !important;
#   border-bottom: 3px solid transparent !important;
#   border-radius: 12px 12px 0 0 !important;
#   padding: 10px 16px !important;
# }

# .gradio-container .tab-nav button.selected {
#   color: #843130 !important;
#   background: var(--glass-bg-strong) !important;
#   border-color: var(--glass-border) !important;
#   border-bottom: 3px solid var(--rose) !important;
# }

# .cs-form-panel {
#   background: var(--glass-bg) !important;
#   backdrop-filter: blur(18px) saturate(145%) !important;
#   -webkit-backdrop-filter: blur(18px) saturate(145%) !important;
#   border: 1.5px solid var(--glass-border) !important;
#   outline: 2px solid rgba(198, 192, 156, 0.65) !important;
#   border-radius: 18px !important;
#   padding: 20px !important;
#   box-shadow: var(--glass-shadow) !important;
# }

# .cs-form-panel .block {
#   background: transparent !important;
#   border: none !important;
#   box-shadow: none !important;
#   padding: 0 !important;
#   margin-bottom: 14px !important;
# }

# .cs-form-panel label span,
# .cs-form-panel .block-label {
#   background: rgba(255, 201, 139, 0.88) !important;
#   color: #382B28 !important;
#   font-weight: 700 !important;
#   font-size: 13px !important;
#   padding: 4px 12px !important;
#   border-radius: 999px !important;
#   border: 1px solid rgba(255, 255, 255, 0.75) !important;
#   display: inline-block !important;
#   margin-bottom: 6px !important;
# }

# .cs-form-panel textarea,
# .cs-form-panel input[type="text"] {
#   background: var(--glass-bg-strong) !important;
#   backdrop-filter: blur(10px) !important;
#   color: var(--ink) !important;
#   border: 1.5px solid rgba(255, 255, 255, 0.85) !important;
#   border-radius: 12px !important;
#   font-size: 14.5px !important;
# }

# .cs-form-panel textarea:focus,
# .cs-form-panel input[type="text"]:focus {
#   border-color: var(--apricot) !important;
#   box-shadow: 0 0 0 3px rgba(255, 178, 132, 0.35) !important;
#   outline: none !important;
# }

# .gradio-container button.primary {
#   background: linear-gradient(110deg, rgba(231, 151, 150, 0.92) 0%, rgba(255, 178, 132, 0.94) 100%) !important;
#   color: #2E211E !important;
#   border: 1px solid rgba(255, 255, 255, 0.78) !important;
#   border-radius: 12px !important;
#   font-weight: 700 !important;
#   font-size: 15px !important;
#   padding: 12px 18px !important;
#   width: 100% !important;
#   box-shadow: 0 8px 20px rgba(183, 106, 104, 0.25) !important;
# }

# .gradio-container button.primary:hover {
#   background: linear-gradient(110deg, rgba(255, 178, 132, 0.96) 0%, rgba(255, 201, 139, 0.96) 100%) !important;
#   color: #2E211E !important;
# }

# .gradio-container .examples-table,
# .gradio-container .examples-table table,
# .gradio-container .examples-table .table-wrap,
# .gradio-container [data-testid="examples"] table,
# .gradio-container .gradio-examples table {
#   background: var(--glass-bg) !important;
#   backdrop-filter: blur(14px) !important;
#   color: var(--ink) !important;
#   border: 1.5px solid var(--glass-border) !important;
#   border-radius: 14px !important;
#   box-shadow: var(--glass-shadow) !important;
# }

# .gradio-container .examples-table tbody tr,
# .gradio-container .examples-table tbody tr td,
# .gradio-container .examples-table .gallery-item,
# .gradio-container [data-testid="examples"] tbody tr,
# .gradio-container [data-testid="examples"] tbody tr td {
#   background: rgba(255, 250, 246, 0.65) !important;
#   color: var(--ink) !important;
# }

# .gradio-container .examples-table tbody tr:hover,
# .gradio-container .examples-table tbody tr:hover td,
# .gradio-container .examples-table tbody tr td:hover,
# .gradio-container .examples-table .gallery-item:hover,
# .gradio-container [data-testid="examples"] tbody tr:hover,
# .gradio-container [data-testid="examples"] tbody tr:hover td,
# .gradio-container [data-testid="examples"] button:hover {
#   background: rgba(198, 192, 156, 0.88) !important;
#   background-color: rgba(198, 192, 156, 0.88) !important;
#   color: #2E211E !important;
# }

# .gradio-container .examples-table tbody tr:hover *,
# .gradio-container .examples-table .gallery-item:hover *,
# .gradio-container [data-testid="examples"] tbody tr:hover *,
# .gradio-container [data-testid="examples"] button:hover * {
#   color: #2E211E !important;
# }

# .cs-summary {
#   background: var(--glass-bg);
#   backdrop-filter: blur(16px) saturate(140%);
#   -webkit-backdrop-filter: blur(16px) saturate(140%);
#   border: 1.5px solid var(--glass-border);
#   border-radius: 16px;
#   padding: 15px 20px;
#   margin-bottom: 12px;
#   display: flex;
#   flex-wrap: wrap;
#   align-items: center;
#   justify-content: space-between;
#   gap: 10px;
#   box-shadow: var(--glass-shadow);
# }

# .cs-summary-total { font-family: 'Newsreader', Georgia, serif; font-size: 20px; font-weight: 700; color: var(--ink); }
# .cs-badges { display: flex; flex-wrap: wrap; gap: 8px; }

# .cs-badge {
#   display: inline-flex;
#   align-items: center;
#   gap: 6px;
#   padding: 4px 12px;
#   border-radius: 999px;
#   font-size: 13px;
#   font-weight: 600;
#   border: 1px solid transparent;
#   backdrop-filter: blur(8px);
# }

# .verdict-verified { background: var(--ok-bg); color: var(--ok-fg); border-color: var(--ok-bd); }
# .verdict-warn { background: var(--warn-bg); color: var(--warn-fg); border-color: var(--warn-bd); }
# .verdict-fake { background: var(--fake-bg); color: var(--fake-fg); border-color: var(--fake-bd); }

# .cs-card {
#   background: var(--glass-bg);
#   backdrop-filter: blur(16px) saturate(140%);
#   -webkit-backdrop-filter: blur(16px) saturate(140%);
#   border: 1.5px solid var(--glass-border);
#   border-left: 5px solid var(--sage);
#   border-radius: 16px;
#   padding: 16px 20px;
#   margin-bottom: 12px;
#   box-shadow: var(--glass-shadow);
# }

# .cs-card-top {
#   display: flex;
#   flex-wrap: wrap;
#   align-items: center;
#   justify-content: space-between;
#   gap: 8px;
#   margin-bottom: 8px;
#   padding-bottom: 8px;
#   border-bottom: 1px dashed var(--rule);
# }

# .cs-index { font-size: 12px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); }
# .cs-card-title { font-family: 'Newsreader', Georgia, serif; font-size: 19px; font-weight: 600; line-height: 1.3; color: var(--ink); margin: 0 0 10px; }
# .cs-rows { display: grid; gap: 6px; font-size: 14px; line-height: 1.48; }
# .cs-label { font-weight: 700; color: var(--muted); margin-right: 4px; }

# .cs-quote {
#   margin-top: 12px;
#   padding: 10px 14px;
#   background: rgba(245, 206, 199, 0.48);
#   border-left: 4px solid var(--rose);
#   border-radius: 0 10px 10px 0;
#   font-size: 14px;
#   color: var(--ink);
# }

# .cs-link { color: #843130; font-weight: 600; text-decoration: underline; word-break: break-all; }

# .cs-notice, .cs-grounded {
#   background: var(--glass-bg);
#   backdrop-filter: blur(16px) saturate(140%);
#   -webkit-backdrop-filter: blur(16px) saturate(140%);
#   border: 1.5px solid var(--glass-border);
#   border-radius: 16px;
#   padding: 16px 20px;
#   color: var(--ink);
#   font-size: 14.5px;
#   box-shadow: var(--glass-shadow);
# }

# .cs-grounded h3 { font-family: 'Newsreader', Georgia, serif; font-size: 20px; margin: 0 0 10px; }
# .cs-grounded ol { padding-left: 20px; margin: 8px 0 14px; }
# .cs-grounded li { margin-bottom: 8px; line-height: 1.48; }

# .cs-footer {
#   margin-top: 14px;
#   padding: 12px 16px;
#   background: rgba(255, 249, 244, 0.46);
#   backdrop-filter: blur(10px);
#   border: 1px solid rgba(255, 255, 255, 0.65);
#   border-radius: 12px;
#   color: var(--muted);
#   font-size: 13px;
#   text-align: center;
# }

# @media (max-width: 640px) {
#   .cs-header { flex-direction: column; align-items: flex-start; gap: 12px; padding: 18px; }
# }
# """

# HEAD_STYLE = f"<style>{GLASS_CSS}</style>"

# DISCLAIMER_HTML = (
#     '<div class="cs-footer">'
#     "This tool helps you check; it is not a final judgement. "
#     "Journals missing from the databases appear as 'check manually'."
#     "</div>"
# )


# def _esc(val):
#     return html.escape(str(val or ""))


# def _verdict_badge(verdict):
#     meta = VERDICT_META.get(
#         verdict, {"icon": "•", "label": verdict or "Unknown", "cls": "verdict-warn"}
#     )
#     return (
#         f'<span class="cs-badge {meta["cls"]}">'
#         f'{_esc(meta["icon"])} {_esc(meta["label"])}</span>'
#     )


# def _render_notice(message, is_error=False):
#     border = "border-left: 4px solid var(--fake-fg);" if is_error else ""
#     return f'<div class="cs-notice" style="{border}">{_esc(message)}</div>'


# def render(results):
#     if not results:
#         return _render_notice(
#             "No citations were found in that text. Paste an answer that includes its references."
#         )

#     counts = {}
#     for r in results:
#         v = r["verdict"]
#         counts[v] = counts.get(v, 0) + 1

#     badges_html = "".join(
#         f'<span class="cs-badge {VERDICT_META.get(k, {"cls": "verdict-warn"})["cls"]}">'
#         f'{_esc(VERDICT_META.get(k, {"icon": "•"})["icon"])} {v} {_esc(k)}</span>'
#         for k, v in counts.items()
#     )

#     parts = [
#         '<div class="cs-summary">',
#         f'<div class="cs-summary-total">{len(results)} citation(s) checked</div>',
#         f'<div class="cs-badges">{badges_html}</div>',
#         "</div>",
#     ]

#     for i, r in enumerate(results, 1):
#         rows = []
#         if r.get("problems"):
#             rows.append(
#                 f'<div class="cs-row"><span class="cs-label">Why:</span> '
#                 f'{_esc("; ".join(r["problems"]))}</div>'
#             )

#         rec = r.get("rec")
#         if rec:
#             rows.append(
#                 f'<div class="cs-row"><span class="cs-label">Official record ({_esc(rec["source"])}):</span> '
#                 f'{_esc(rec["title"])} ({_esc(rec["year"])}, {_esc(rec["journal"])})</div>'
#             )

#         if r.get("fix"):
#             doi = _esc(r["fix"])
#             link = f"https://doi.org/{doi}"
#             if r.get("doi_rec"):
#                 rows.append(
#                     f'<div class="cs-row"><span class="cs-label">The DOI you gave opens:</span> '
#                     f'{_esc(r["doi_rec"]["title"])}</div>'
#                 )
#                 rows.append(
#                     f'<div class="cs-row"><span class="cs-label">A paper with your title exists, DOI:</span> '
#                     f'<a class="cs-link" href="{link}" target="_blank" rel="noopener">{doi}</a></div>'
#                 )
#             else:
#                 rows.append(
#                     f'<div class="cs-row"><span class="cs-label">Corrected DOI:</span> '
#                     f'<a class="cs-link" href="{link}" target="_blank" rel="noopener">{doi}</a></div>'
#                 )

#         if r["label"] != "cannot_tell" or r.get("note"):
#             rel_text = RELEVANCE.get(r["label"], r["label"])
#             reason = f". {r['reason']}" if r.get("reason") else ""
#             rows.append(
#                 f'<div class="cs-row"><span class="cs-label">Does it answer your question?</span> '
#                 f'{_esc(rel_text + reason)}</div>'
#             )
#         else:
#             rows.append(
#                 '<div class="cs-row"><span class="cs-label">Does it answer your question?</span> '
#                 "Not checked (no abstract available)</div>"
#             )

#         if r.get("note"):
#             rows.append(f'<div class="cs-row">{_esc(r["note"])}</div>')

#         quote_html = ""
#         if r.get("explanation"):
#             quote_html = f'<div class="cs-quote">{_esc(r["explanation"])}</div>'

#         parts.append(
#             '<article class="cs-card">'
#             '<div class="cs-card-top">'
#             f'<span class="cs-index">Reference #{i}</span>'
#             f'{_verdict_badge(r["verdict"])}'
#             "</div>"
#             f'<h3 class="cs-card-title">{_esc(r["title"])}</h3>'
#             f'<div class="cs-rows">{"".join(rows)}</div>'
#             f"{quote_html}"
#             "</article>"
#         )

#     parts.append(DISCLAIMER_HTML)
#     return "\n".join(parts)


# def check(question, answer):
#     if not (answer or "").strip():
#         return _render_notice("Paste a chatbot answer that includes references.")
#     try:
#         return render(verifier.verify_answer((question or "").strip(), answer))
#     except llm.LLMError as e:
#         return _render_notice(f"⚠️ {e}", is_error=True)
#     except requests.RequestException:
#         return _render_notice(
#             "⚠️ Could not reach the scholarly databases. Please try again in a minute.",
#             is_error=True,
#         )


# def fix(question):
#     if not (question or "").strip():
#         return _render_notice("Type a question first.")
#     try:
#         g = verifier.grounded_answer(question.strip())
#     except llm.LLMError as e:
#         return _render_notice(f"⚠️ {e}", is_error=True)
#     except requests.RequestException:
#         return _render_notice(
#             "⚠️ Could not reach the scholarly databases. Please try again in a minute.",
#             is_error=True,
#         )

#     parts = [
#         '<div class="cs-grounded">',
#         "<h3>Answer using only papers retrieved from the database</h3>",
#         f"<p>{_esc(g['answer']).replace(chr(10), '<br>')}</p>",
#     ]
#     if g.get("sources"):
#         parts.append("<h3>Sources</h3><ol>")
#         for s in g["sources"]:
#             link = html.escape(str(s["link"]), quote=True)
#             parts.append(
#                 f"<li><strong>{_esc(s['title'])}</strong> "
#                 f"({_esc(s['year'])}, {_esc(s['journal'])}) — "
#                 f'<a class="cs-link" href="{link}" target="_blank" rel="noopener">DOI link</a></li>'
#             )
#         parts.append("</ol>")
#         parts.append(
#             '<div class="cs-quote">Every source above is a real record from the database, '
#             "so the chatbot cannot cite a paper that does not exist. "
#             "Check that each source truly supports the sentence it is attached to.</div>"
#         )
#     parts.append("</div>")
#     parts.append(DISCLAIMER_HTML)
#     return "\n".join(parts)


# with gr.Blocks(title="CiteSure AI", theme=gr.themes.Base(), head=HEAD_STYLE) as demo:
#     gr.HTML(
#         '<header class="cs-header">'
#         f'<div class="cs-logo-wrap">{LOGO_SVG}</div>'
#         '<div class="cs-header-copy">'
#         '<h1 class="cs-title">CiteSure AI</h1>'
#         '<p class="cs-sub">'
#         "Paste a chatbot's answer with its references. The databases (Crossref, OpenAlex) decide whether each "
#         "paper exists; the LLM only reads abstracts and explains."
#         "</p>"
#         "</div>"
#         "</header>"
#     )

#     with gr.Tabs():
#         with gr.Tab("Check a chatbot answer"):
#             with gr.Column(elem_classes=["cs-form-panel"]):
#                 q = gr.Textbox(
#                     label="Your question",
#                     placeholder="What did you ask the chatbot?",
#                 )
#                 a = gr.Textbox(
#                     label="Chatbot answer (with its references)",
#                     lines=8,
#                     placeholder="Paste the chatbot's answer and numbered/DOI references here...",
#                 )
#                 btn = gr.Button("Check citations", variant="primary")
#             gr.Examples(
#                 examples=[[EXAMPLE_Q1, EXAMPLE_A1], [EXAMPLE_Q2, EXAMPLE_A2]],
#                 inputs=[q, a],
#                 label="Try an example",
#             )
#             out = gr.HTML(
#                 value=_render_notice(
#                     "Run a check (or click an example) to see the summary and per-reference cards."
#                 )
#             )
#             btn.click(
#                 fn=lambda: _render_notice("Checking citations against Crossref & OpenAlex…"),
#                 outputs=out,
#             ).then(check, [q, a], out)

#         with gr.Tab("Answer from real papers"):
#             with gr.Column(elem_classes=["cs-form-panel"]):
#                 q2 = gr.Textbox(
#                     label="Your question",
#                     placeholder="e.g. effect of UPI on street vendor income in India",
#                 )
#                 btn2 = gr.Button("Answer using retrieved papers only", variant="primary")
#             out2 = gr.HTML(
#                 value=_render_notice(
#                     "Ask a question to generate an answer grounded in retrieved database records."
#                 )
#             )
#             btn2.click(
#                 fn=lambda: _render_notice("Retrieving papers and drafting a grounded answer…"),
#                 outputs=out2,
#             ).then(fix, q2, out2)

# if __name__ == "__main__":
#     demo.launch()

#-----neumorphic design trial-(672-1347 line). -------------------------------------------
# """app.py - web interface (Gradio) for CiteSure AI.

# Run:   python app.py      then open the link it prints (inside Google Colab it appears below the cell).
# Needs: GROQ_API_KEY (or GEMINI_API_KEY with LLM_PROVIDER=gemini). See README.md.
# """
# import html

# import gradio as gr
# import requests

# import llm
# import verifier

# VERDICT_META = {
#     "Verified": {"icon": "✅", "label": "Verified", "cls": "verdict-verified"},
#     "Needs human check": {"icon": "⚠️", "label": "Needs human check", "cls": "verdict-warn"},
#     "Likely fabricated": {"icon": "❌", "label": "Likely fabricated", "cls": "verdict-fake"},
#     "Error": {"icon": "⚠️", "label": "Error", "cls": "verdict-warn"},
# }

# RELEVANCE = {
#     "supports": "Supports what you asked about",
#     "partly": "Only partly answers what you asked about",
#     "does_not_address": "Does not appear to answer what you asked about",
#     "cannot_tell": "Not checked (no abstract available)",
# }

# EXAMPLE_Q1 = "Which papers study microplastics in Ganga river sediments?"
# EXAMPLE_A1 = """Here are papers on microplastics in the Ganga:
# 1. Microplastic pollution in the sediment of the Ganga River, India: Occurrence, distribution, and ecological risk assessment. K. N. Singh et al., Environmental Pollution, 2021. DOI: 10.1016/j.envpol.2021.116634
# 2. The distribution and characterisation of microplastics in air, surface water and sediment within a major river system. I. E. Napper et al., Science of the Total Environment, 2023. DOI: 10.1016/j.scitotenv.2023.166640
# 3. Characteristics and spatial distribution of microplastics in the lower Ganga River water and sediment. N. Singh et al., Marine Pollution Bulletin, 2021. DOI: 10.1016/j.marpolbul.2021.111960"""

# EXAMPLE_Q2 = "What is the effect of PM-KISAN direct cash transfers on small farmer incomes in India?"
# EXAMPLE_A2 = """PM-KISAN has been studied in several papers:
# 1. Determinants of Adoption of PM-KISAN Scheme: Empirical Evidence from Jhajjar District in Haryana. P. Kumari and S. Dahiya, Journal of Rural Development, 2022. DOI: 10.25175/jrd/2022/v41/i4/166259
# 2. Performance of cash transfer program on farmers' livelihood: evidence from PM-KISAN scheme of India. B. Ghosh et al., Frontiers in Sustainable Food Systems, 2024. DOI: 10.3389/fsufs.2024.1478795"""

# LOGO_SVG = """<svg class="cs-logo-svg" viewBox="0 0 120 92" width="104" height="80" aria-hidden="true">
#   <path d="M12 22 C28 16, 48 18, 60 30 C72 18, 92 16, 108 22 L108 68 C92 63, 72 65, 60 77 C48 65, 28 63, 12 68 Z"
#         fill="none" stroke="#9D9672" stroke-width="5.5" stroke-linejoin="round"/>
#   <path d="M60 30 L60 77" fill="none" stroke="#9D9672" stroke-width="5" stroke-linecap="round"/>
#   <path d="M22 33 C34 29, 46 31, 53 38" fill="none" stroke="#9D9672" stroke-width="3.2" stroke-linecap="round" opacity="0.8"/>
#   <path d="M98 33 C86 29, 74 31, 67 38" fill="none" stroke="#9D9672" stroke-width="3.2" stroke-linecap="round" opacity="0.8"/>
#   <circle cx="64" cy="52" r="16.5" fill="#F6EAE4" stroke="#B76A68" stroke-width="5.5"/>
#   <path d="M57.5 52.5 L62.5 57.5 L71.5 47.5" fill="none" stroke="#B76A68" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
#   <line x1="76.5" y1="64.5" x2="92" y2="80" stroke="#B76A68" stroke-width="7.5" stroke-linecap="round"/>
# </svg>"""

# NEU_CSS = """
# @import url('https://fonts.googleapis.com/css2?family=Newsreader:wght@600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

# :root, .dark, body, body.dark, .gradio-container, .gradio-container.dark {
#   --neu-bg: #F6EAE4;
#   --neu-surface: #F6EAE4;
#   --neu-light: #FFFFFF;
#   --neu-dark: #D6C2BA;

#   --neu-out: 9px 9px 18px var(--neu-dark), -9px -9px 18px var(--neu-light);
#   --neu-out-sm: 5px 5px 10px var(--neu-dark), -5px -5px 10px var(--neu-light);
#   --neu-in: inset 5px 5px 10px var(--neu-dark), inset -5px -5px 10px var(--neu-light);
#   --neu-in-sm: inset 3px 3px 6px var(--neu-dark), inset -3px -3px 6px var(--neu-light);

#   --body-background-fill: #F6EAE4 !important;
#   --background-fill-primary: #F6EAE4 !important;
#   --background-fill-secondary: #EFE1DA !important;
#   --block-background-fill: #F6EAE4 !important;
#   --input-background-fill: #F6EAE4 !important;
#   --panel-background-fill: #F6EAE4 !important;
#   --body-text-color: #382B28 !important;
#   --block-label-text-color: #382B28 !important;
#   --block-title-text-color: #382B28 !important;
#   --border-color-primary: transparent !important;
#   --color-accent: #E79796 !important;
#   --button-primary-background-fill: #E79796 !important;
#   --button-primary-background-fill-hover: #FFB284 !important;
#   --button-primary-text-color: #2E211E !important;
#   --table-even-background-fill: #F6EAE4 !important;
#   --table-odd-background-fill: #F2E4DD !important;

#   --blush: #F5CEC7;
#   --rose: #E79796;
#   --peach: #FFC98B;
#   --apricot: #FFB284;
#   --sage: #C6C09C;

#   --ink: #382B28;
#   --muted: #695752;
#   --rule: rgba(198, 192, 156, 0.72);

#   --ok-bg: #EAE8D2;
#   --ok-fg: #454629;
#   --ok-bd: #C6C09C;

#   --warn-bg: #FCE8CA;
#   --warn-fg: #7A4B11;
#   --warn-bd: #FFC98B;

#   --fake-bg: #F5D7D2;
#   --fake-fg: #843130;
#   --fake-bd: #E79796;
# }

# html, body, gradio-app, .gradio-container, .main, .wrap {
#   background: var(--neu-bg) !important;
#   color: var(--ink) !important;
#   font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
# }

# .gradio-container {
#   max-width: 1080px !important;
#   margin: 0 auto !important;
#   padding-top: 22px !important;
#   padding-bottom: 32px !important;
# }

# .gradio-container .column,
# .gradio-container .block,
# .gradio-container .html-container {
#   min-width: 0 !important;
#   overflow-wrap: anywhere !important;
# }

# .cs-header {
#   position: relative;
#   display: flex;
#   align-items: center;
#   gap: 20px;
#   width: 100%;
#   max-width: 1080px;
#   box-sizing: border-box;
#   background: var(--neu-surface);
#   border: none;
#   border-radius: 22px;
#   padding: 22px 28px;
#   margin: 0 auto 20px;
#   box-shadow: var(--neu-out);
#   overflow: hidden;
# }

# .cs-header::before {
#   content: "";
#   position: absolute;
#   inset: 0 0 auto 0;
#   height: 4px;
#   background: linear-gradient(90deg, var(--sage) 0%, var(--peach) 52%, var(--rose) 100%);
#   opacity: 0.95;
# }

# .cs-logo-wrap {
#   flex: 0 0 auto;
#   display: flex;
#   align-items: center;
#   justify-content: center;
#   width: auto;
#   height: auto;
#   padding: 0;
#   border-radius: 0;
#   background: transparent;
#   border: none;
#   box-shadow: none;
# }

# .cs-logo-svg {
#   display: block;
#   width: clamp(76px, 9.5vw, 104px);
#   height: auto;
#   filter: drop-shadow(3px 4px 6px rgba(154, 122, 110, 0.28));
# }

# .cs-header-copy {
#   min-width: 0;
# }

# .cs-title {
#   font-family: 'Newsreader', Georgia, serif !important;
#   font-size: clamp(30px, 3.8vw, 42px) !important;
#   font-weight: 700 !important;
#   font-style: normal !important;
#   line-height: 1.12 !important;
#   color: var(--ink) !important;
#   margin: 0 0 6px !important;
#   letter-spacing: -0.01em;
# }

# .cs-sub {
#   margin: 0 !important;
#   color: var(--muted) !important;
#   font-size: 15px !important;
#   line-height: 1.48 !important;
# }

# .gradio-container .tab-nav {
#   border-bottom: none !important;
#   gap: 12px !important;
#   margin-bottom: 18px !important;
#   padding: 4px 2px !important;
# }

# .gradio-container .tab-nav button {
#   font-family: 'Plus Jakarta Sans', sans-serif !important;
#   font-weight: 600 !important;
#   color: var(--muted) !important;
#   background: var(--neu-surface) !important;
#   border: none !important;
#   border-radius: 14px !important;
#   padding: 10px 18px !important;
#   box-shadow: var(--neu-out-sm) !important;
#   transition: box-shadow 0.15s ease, color 0.15s ease !important;
# }

# .gradio-container .tab-nav button:hover {
#   color: var(--ink) !important;
# }

# .gradio-container .tab-nav button.selected {
#   color: #843130 !important;
#   background: var(--neu-surface) !important;
#   box-shadow: var(--neu-in-sm) !important;
#   border-bottom: 2px solid var(--rose) !important;
# }

# .cs-form-panel {
#   background: var(--neu-surface) !important;
#   border: none !important;
#   outline: none !important;
#   border-radius: 22px !important;
#   padding: 24px !important;
#   box-shadow: var(--neu-out) !important;
#   margin-bottom: 18px !important;
# }

# .cs-form-panel .block {
#   background: transparent !important;
#   border: none !important;
#   box-shadow: none !important;
#   padding: 0 !important;
#   margin-bottom: 16px !important;
# }

# .cs-form-panel label span,
# .cs-form-panel .block-label {
#   background: #FCE3C2 !important;
#   color: #382B28 !important;
#   font-weight: 700 !important;
#   font-size: 13px !important;
#   padding: 5px 14px !important;
#   border-radius: 999px !important;
#   border: none !important;
#   box-shadow: 3px 3px 6px var(--neu-dark), -3px -3px 6px var(--neu-light) !important;
#   display: inline-block !important;
#   margin-bottom: 8px !important;
# }

# .cs-form-panel textarea,
# .cs-form-panel input[type="text"] {
#   background: var(--neu-surface) !important;
#   color: var(--ink) !important;
#   border: none !important;
#   border-radius: 14px !important;
#   font-size: 14.5px !important;
#   box-shadow: var(--neu-in) !important;
#   padding: 12px 14px !important;
# }

# .cs-form-panel textarea:focus,
# .cs-form-panel input[type="text"]:focus {
#   box-shadow: var(--neu-in), 0 0 0 2px var(--apricot) !important;
#   outline: none !important;
# }

# .gradio-container button.primary {
#   background: linear-gradient(145deg, #EE9F9E 0%, #FFB284 100%) !important;
#   color: #2E211E !important;
#   border: none !important;
#   border-radius: 14px !important;
#   font-weight: 700 !important;
#   font-size: 15px !important;
#   padding: 13px 20px !important;
#   width: 100% !important;
#   box-shadow: 6px 6px 14px #CFB8B0, -6px -6px 14px #FFFFFF !important;
#   transition: transform 0.12s ease, box-shadow 0.12s ease !important;
# }

# .gradio-container button.primary:hover {
#   background: linear-gradient(145deg, #FFB284 0%, #FFC98B 100%) !important;
#   color: #2E211E !important;
#   box-shadow: 4px 4px 10px #CFB8B0, -4px -4px 10px #FFFFFF !important;
# }

# .gradio-container button.primary:active {
#   transform: translateY(1px);
#   box-shadow: inset 4px 4px 9px rgba(132, 69, 64, 0.28), inset -4px -4px 9px rgba(255, 255, 255, 0.45) !important;
# }

# .gradio-container .examples-table,
# .gradio-container .examples-table table,
# .gradio-container .examples-table .table-wrap,
# .gradio-container [data-testid="examples"] table,
# .gradio-container .gradio-examples table {
#   background: var(--neu-surface) !important;
#   color: var(--ink) !important;
#   border: none !important;
#   border-radius: 18px !important;
#   box-shadow: var(--neu-out) !important;
#   overflow: hidden !important;
# }

# .gradio-container .examples-table tbody tr,
# .gradio-container .examples-table tbody tr td,
# .gradio-container .examples-table .gallery-item,
# .gradio-container [data-testid="examples"] tbody tr,
# .gradio-container [data-testid="examples"] tbody tr td {
#   background: var(--neu-surface) !important;
#   color: var(--ink) !important;
#   border-color: rgba(214, 194, 186, 0.55) !important;
# }

# .gradio-container .examples-table tbody tr:hover,
# .gradio-container .examples-table tbody tr:hover td,
# .gradio-container .examples-table tbody tr td:hover,
# .gradio-container .examples-table .gallery-item:hover,
# .gradio-container [data-testid="examples"] tbody tr:hover,
# .gradio-container [data-testid="examples"] tbody tr:hover td,
# .gradio-container [data-testid="examples"] button:hover {
#   background: rgba(198, 192, 156, 0.72) !important;
#   background-color: rgba(198, 192, 156, 0.72) !important;
#   color: #2E211E !important;
# }

# .gradio-container .examples-table tbody tr:hover *,
# .gradio-container .examples-table .gallery-item:hover *,
# .gradio-container [data-testid="examples"] tbody tr:hover *,
# .gradio-container [data-testid="examples"] button:hover * {
#   color: #2E211E !important;
# }

# .cs-summary {
#   background: var(--neu-surface);
#   border: none;
#   border-radius: 18px;
#   padding: 16px 22px;
#   margin-bottom: 16px;
#   display: flex;
#   flex-wrap: wrap;
#   align-items: center;
#   justify-content: space-between;
#   gap: 10px;
#   box-shadow: var(--neu-out);
# }

# .cs-summary-total { font-family: 'Newsreader', Georgia, serif; font-size: 20px; font-weight: 700; color: var(--ink); }
# .cs-badges { display: flex; flex-wrap: wrap; gap: 10px; }

# .cs-badge {
#   display: inline-flex;
#   align-items: center;
#   gap: 6px;
#   padding: 5px 13px;
#   border-radius: 999px;
#   font-size: 13px;
#   font-weight: 600;
#   border: 1px solid transparent;
#   box-shadow: var(--neu-out-sm);
# }

# .verdict-verified { background: var(--ok-bg); color: var(--ok-fg); border-color: var(--ok-bd); }
# .verdict-warn { background: var(--warn-bg); color: var(--warn-fg); border-color: var(--warn-bd); }
# .verdict-fake { background: var(--fake-bg); color: var(--fake-fg); border-color: var(--fake-bd); }

# .cs-card {
#   background: var(--neu-surface);
#   border: none;
#   border-left: 5px solid var(--sage);
#   border-radius: 18px;
#   padding: 18px 22px;
#   margin-bottom: 16px;
#   box-shadow: var(--neu-out);
# }

# .cs-card-top {
#   display: flex;
#   flex-wrap: wrap;
#   align-items: center;
#   justify-content: space-between;
#   gap: 8px;
#   margin-bottom: 10px;
#   padding-bottom: 10px;
#   border-bottom: 1px dashed var(--rule);
# }

# .cs-index { font-size: 12px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); }
# .cs-card-title { font-family: 'Newsreader', Georgia, serif; font-size: 19px; font-weight: 600; line-height: 1.3; color: var(--ink); margin: 0 0 10px; }
# .cs-rows { display: grid; gap: 6px; font-size: 14px; line-height: 1.48; }
# .cs-label { font-weight: 700; color: var(--muted); margin-right: 4px; }

# .cs-quote {
#   margin-top: 14px;
#   padding: 12px 16px;
#   background: var(--neu-surface);
#   border-left: 4px solid var(--rose);
#   border-radius: 0 12px 12px 0;
#   font-size: 14px;
#   color: var(--ink);
#   box-shadow: var(--neu-in-sm);
# }

# .cs-link { color: #843130; font-weight: 600; text-decoration: underline; word-break: break-all; }

# .cs-notice, .cs-grounded {
#   background: var(--neu-surface);
#   border: none;
#   border-radius: 18px;
#   padding: 18px 22px;
#   color: var(--ink);
#   font-size: 14.5px;
#   box-shadow: var(--neu-out);
# }

# .cs-grounded h3 { font-family: 'Newsreader', Georgia, serif; font-size: 20px; margin: 0 0 10px; }
# .cs-grounded ol { padding-left: 20px; margin: 8px 0 14px; }
# .cs-grounded li { margin-bottom: 8px; line-height: 1.48; }

# .cs-footer {
#   margin-top: 18px;
#   padding: 13px 18px;
#   background: var(--neu-surface);
#   border: none;
#   border-radius: 14px;
#   color: var(--muted);
#   font-size: 13px;
#   text-align: center;
#   box-shadow: var(--neu-out-sm);
# }

# @media (max-width: 640px) {
#   .cs-header { flex-direction: column; align-items: flex-start; gap: 12px; padding: 18px; }
# }
# """

# HEAD_STYLE = f"<style>{NEU_CSS}</style>"

# DISCLAIMER_HTML = (
#     '<div class="cs-footer">'
#     "This tool helps you check; it is not a final judgement. "
#     "Journals missing from the databases appear as 'check manually'."
#     "</div>"
# )


# def _esc(val):
#     return html.escape(str(val or ""))


# def _verdict_badge(verdict):
#     meta = VERDICT_META.get(
#         verdict, {"icon": "•", "label": verdict or "Unknown", "cls": "verdict-warn"}
#     )
#     return (
#         f'<span class="cs-badge {meta["cls"]}">'
#         f'{_esc(meta["icon"])} {_esc(meta["label"])}</span>'
#     )


# def _render_notice(message, is_error=False):
#     border = "border-left: 4px solid var(--fake-fg);" if is_error else ""
#     return f'<div class="cs-notice" style="{border}">{_esc(message)}</div>'


# def render(results):
#     if not results:
#         return _render_notice(
#             "No citations were found in that text. Paste an answer that includes its references."
#         )

#     counts = {}
#     for r in results:
#         v = r["verdict"]
#         counts[v] = counts.get(v, 0) + 1

#     badges_html = "".join(
#         f'<span class="cs-badge {VERDICT_META.get(k, {"cls": "verdict-warn"})["cls"]}">'
#         f'{_esc(VERDICT_META.get(k, {"icon": "•"})["icon"])} {v} {_esc(k)}</span>'
#         for k, v in counts.items()
#     )

#     parts = [
#         '<div class="cs-summary">',
#         f'<div class="cs-summary-total">{len(results)} citation(s) checked</div>',
#         f'<div class="cs-badges">{badges_html}</div>',
#         "</div>",
#     ]

#     for i, r in enumerate(results, 1):
#         rows = []
#         if r.get("problems"):
#             rows.append(
#                 f'<div class="cs-row"><span class="cs-label">Why:</span> '
#                 f'{_esc("; ".join(r["problems"]))}</div>'
#             )

#         rec = r.get("rec")
#         if rec:
#             rows.append(
#                 f'<div class="cs-row"><span class="cs-label">Official record ({_esc(rec["source"])}):</span> '
#                 f'{_esc(rec["title"])} ({_esc(rec["year"])}, {_esc(rec["journal"])})</div>'
#             )

#         if r.get("fix"):
#             doi = _esc(r["fix"])
#             link = f"https://doi.org/{doi}"
#             if r.get("doi_rec"):
#                 rows.append(
#                     f'<div class="cs-row"><span class="cs-label">The DOI you gave opens:</span> '
#                     f'{_esc(r["doi_rec"]["title"])}</div>'
#                 )
#                 rows.append(
#                     f'<div class="cs-row"><span class="cs-label">A paper with your title exists, DOI:</span> '
#                     f'<a class="cs-link" href="{link}" target="_blank" rel="noopener">{doi}</a></div>'
#                 )
#             else:
#                 rows.append(
#                     f'<div class="cs-row"><span class="cs-label">Corrected DOI:</span> '
#                     f'<a class="cs-link" href="{link}" target="_blank" rel="noopener">{doi}</a></div>'
#                 )

#         if r["label"] != "cannot_tell" or r.get("note"):
#             rel_text = RELEVANCE.get(r["label"], r["label"])
#             reason = f". {r['reason']}" if r.get("reason") else ""
#             rows.append(
#                 f'<div class="cs-row"><span class="cs-label">Does it answer your question?</span> '
#                 f'{_esc(rel_text + reason)}</div>'
#             )
#         else:
#             rows.append(
#                 '<div class="cs-row"><span class="cs-label">Does it answer your question?</span> '
#                 "Not checked (no abstract available)</div>"
#             )

#         if r.get("note"):
#             rows.append(f'<div class="cs-row">{_esc(r["note"])}</div>')

#         quote_html = ""
#         if r.get("explanation"):
#             quote_html = f'<div class="cs-quote">{_esc(r["explanation"])}</div>'

#         parts.append(
#             '<article class="cs-card">'
#             '<div class="cs-card-top">'
#             f'<span class="cs-index">Reference #{i}</span>'
#             f'{_verdict_badge(r["verdict"])}'
#             "</div>"
#             f'<h3 class="cs-card-title">{_esc(r["title"])}</h3>'
#             f'<div class="cs-rows">{"".join(rows)}</div>'
#             f"{quote_html}"
#             "</article>"
#         )

#     parts.append(DISCLAIMER_HTML)
#     return "\n".join(parts)


# def check(question, answer):
#     if not (answer or "").strip():
#         return _render_notice("Paste a chatbot answer that includes references.")
#     try:
#         return render(verifier.verify_answer((question or "").strip(), answer))
#     except llm.LLMError as e:
#         return _render_notice(f"⚠️ {e}", is_error=True)
#     except requests.RequestException:
#         return _render_notice(
#             "⚠️ Could not reach the scholarly databases. Please try again in a minute.",
#             is_error=True,
#         )


# def fix(question):
#     if not (question or "").strip():
#         return _render_notice("Type a question first.")
#     try:
#         g = verifier.grounded_answer(question.strip())
#     except llm.LLMError as e:
#         return _render_notice(f"⚠️ {e}", is_error=True)
#     except requests.RequestException:
#         return _render_notice(
#             "⚠️ Could not reach the scholarly databases. Please try again in a minute.",
#             is_error=True,
#         )

#     parts = [
#         '<div class="cs-grounded">',
#         "<h3>Answer using only papers retrieved from the database</h3>",
#         f"<p>{_esc(g['answer']).replace(chr(10), '<br>')}</p>",
#     ]
#     if g.get("sources"):
#         parts.append("<h3>Sources</h3><ol>")
#         for s in g["sources"]:
#             link = html.escape(str(s["link"]), quote=True)
#             parts.append(
#                 f"<li><strong>{_esc(s['title'])}</strong> "
#                 f"({_esc(s['year'])}, {_esc(s['journal'])}) — "
#                 f'<a class="cs-link" href="{link}" target="_blank" rel="noopener">DOI link</a></li>'
#             )
#         parts.append("</ol>")
#         parts.append(
#             '<div class="cs-quote">Every source above is a real record from the database, '
#             "so the chatbot cannot cite a paper that does not exist. "
#             "Check that each source truly supports the sentence it is attached to.</div>"
#         )
#     parts.append("</div>")
#     parts.append(DISCLAIMER_HTML)
#     return "\n".join(parts)


# with gr.Blocks(title="CiteSure AI", theme=gr.themes.Base(), head=HEAD_STYLE) as demo:
#     gr.HTML(
#         '<header class="cs-header">'
#         f'<div class="cs-logo-wrap">{LOGO_SVG}</div>'
#         '<div class="cs-header-copy">'
#         '<h1 class="cs-title">CiteSure AI</h1>'
#         '<p class="cs-sub">'
#         "Paste a chatbot's answer with its references. The databases (Crossref, OpenAlex) decide whether each "
#         "paper exists; the LLM only reads abstracts and explains."
#         "</p>"
#         "</div>"
#         "</header>"
#     )

#     with gr.Tabs():
#         with gr.Tab("Check a chatbot answer"):
#             with gr.Column(elem_classes=["cs-form-panel"]):
#                 q = gr.Textbox(
#                     label="Your question",
#                     placeholder="What did you ask the chatbot?",
#                 )
#                 a = gr.Textbox(
#                     label="Chatbot answer (with its references)",
#                     lines=8,
#                     placeholder="Paste the chatbot's answer and numbered/DOI references here...",
#                 )
#                 btn = gr.Button("Check citations", variant="primary")
#             gr.Examples(
#                 examples=[[EXAMPLE_Q1, EXAMPLE_A1], [EXAMPLE_Q2, EXAMPLE_A2]],
#                 inputs=[q, a],
#                 label="Try an example",
#             )
#             out = gr.HTML(
#                 value=_render_notice(
#                     "Run a check (or click an example) to see the summary and per-reference cards."
#                 )
#             )
#             btn.click(
#                 fn=lambda: _render_notice("Checking citations against Crossref & OpenAlex…"),
#                 outputs=out,
#             ).then(check, [q, a], out)

#         with gr.Tab("Answer from real papers"):
#             with gr.Column(elem_classes=["cs-form-panel"]):
#                 q2 = gr.Textbox(
#                     label="Your question",
#                     placeholder="e.g. effect of UPI on street vendor income in India",
#                 )
#                 btn2 = gr.Button("Answer using retrieved papers only", variant="primary")
#             out2 = gr.HTML(
#                 value=_render_notice(
#                     "Ask a question to generate an answer grounded in retrieved database records."
#                 )
#             )
#             btn2.click(
#                 fn=lambda: _render_notice("Retrieving papers and drafting a grounded answer…"),
#                 outputs=out2,
#             ).then(fix, q2, out2)

# if __name__ == "__main__":
#     demo.launch()


#---claymorphism (1350-2064)------------------------------------------------------------------
"""app.py - web interface (Gradio) for CiteSure AI.

Run:   python app.py      then open the link it prints (inside Google Colab it appears below the cell).
Needs: GROQ_API_KEY (or GEMINI_API_KEY with LLM_PROVIDER=gemini). See README.md.
"""
import html

import gradio as gr
import requests

import llm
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
  --button-primary-background-fill: #E79796 !important;
  --button-primary-background-fill-hover: #FFB284 !important;
  --button-primary-text-color: #2E211E !important;
  --table-even-background-fill: #FFF8F4 !important;
  --table-odd-background-fill: #F9EAE3 !important;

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
  gap: 14px !important;
  margin-bottom: 18px !important;
  padding: 4px !important;
}

.gradio-container .tab-nav button {
  font-family: 'Plus Jakarta Sans', sans-serif !important;
  font-weight: 700 !important;
  color: var(--muted) !important;
  background: linear-gradient(165deg, #FFFDFB 0%, #F7E8E1 100%) !important;
  border: 2px solid rgba(255, 255, 255, 0.78) !important;
  border-radius: 20px !important;
  padding: 11px 20px !important;
  box-shadow: var(--clay-out-sm) !important;
  transition: transform 0.14s ease, box-shadow 0.14s ease, color 0.14s ease !important;
}

.gradio-container .tab-nav button:hover {
  transform: translateY(-2px);
  color: var(--ink) !important;
}

.gradio-container .tab-nav button.selected {
  color: #843130 !important;
  background: linear-gradient(165deg, #FFE4DC 0%, #F5CEC7 100%) !important;
  border: 2px solid rgba(255, 255, 255, 0.9) !important;
  box-shadow:
    0 8px 16px rgba(183, 106, 104, 0.18),
    inset 0 5px 10px rgba(255, 255, 255, 0.85),
    inset 0 -5px 10px rgba(214, 152, 148, 0.55) !important;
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

/* Recessed clay wells */
.cs-form-panel textarea,
.cs-form-panel input[type="text"] {
  background: #FDF3EE !important;
  color: var(--ink) !important;
  border: 2px solid rgba(255, 255, 255, 0.72) !important;
  border-radius: 18px !important;
  font-size: 14.5px !important;
  box-shadow: var(--clay-in) !important;
  padding: 14px 16px !important;
}

.cs-form-panel textarea:focus,
.cs-form-panel input[type="text"]:focus {
  border-color: var(--apricot) !important;
  box-shadow: var(--clay-in), 0 0 0 4px rgba(255, 178, 132, 0.32) !important;
  outline: none !important;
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

.gradio-container .examples-table tbody tr:hover,
.gradio-container .examples-table tbody tr:hover td,
.gradio-container .examples-table tbody tr td:hover,
.gradio-container .examples-table .gallery-item:hover,
.gradio-container [data-testid="examples"] tbody tr:hover,
.gradio-container [data-testid="examples"] tbody tr:hover td,
.gradio-container [data-testid="examples"] button:hover {
  background: rgba(198, 192, 156, 0.65) !important;
  background-color: rgba(198, 192, 156, 0.65) !important;
  color: #2E211E !important;
}

.gradio-container .examples-table tbody tr:hover *,
.gradio-container .examples-table .gallery-item:hover *,
.gradio-container [data-testid="examples"] tbody tr:hover *,
.gradio-container [data-testid="examples"] button:hover * {
  color: #2E211E !important;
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
    if not (answer or "").strip():
        return _render_notice("Paste a chatbot answer that includes references.")
    try:
        return render(verifier.verify_answer((question or "").strip(), answer))
    except llm.LLMError as e:
        return _render_notice(f"⚠️ {e}", is_error=True)
    except requests.RequestException:
        return _render_notice(
            "⚠️ Could not reach the scholarly databases. Please try again in a minute.",
            is_error=True,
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
        "Paste a chatbot's answer with its references. The databases (Crossref, OpenAlex) decide whether each "
        "paper exists; the LLM only reads abstracts and explains."
        "</p>"
        "</div>"
        "</header>"
    )

    with gr.Tabs():
        with gr.Tab("Check a chatbot answer"):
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
            btn.click(
                fn=lambda: _render_notice("Checking citations against Crossref & OpenAlex…"),
                outputs=out,
            ).then(check, [q, a], out)

        with gr.Tab("Answer from real papers"):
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
    demo.launch()


# mesh gradient (2067-2048)---------------------------------------------------------------------------------------------
# """app.py - web interface (Gradio) for CiteSure AI.

# Run:   python app.py      then open the link it prints (inside Google Colab it appears below the cell).
# Needs: GROQ_API_KEY (or GEMINI_API_KEY with LLM_PROVIDER=gemini). See README.md.
# """
# import html

# import gradio as gr
# import requests

# import llm
# import verifier

# VERDICT_META = {
#     "Verified": {"icon": "✅", "label": "Verified", "cls": "verdict-verified"},
#     "Needs human check": {"icon": "⚠️", "label": "Needs human check", "cls": "verdict-warn"},
#     "Likely fabricated": {"icon": "❌", "label": "Likely fabricated", "cls": "verdict-fake"},
#     "Error": {"icon": "⚠️", "label": "Error", "cls": "verdict-warn"},
# }

# RELEVANCE = {
#     "supports": "Supports what you asked about",
#     "partly": "Only partly answers what you asked about",
#     "does_not_address": "Does not appear to answer what you asked about",
#     "cannot_tell": "Not checked (no abstract available)",
# }

# EXAMPLE_Q1 = "Which papers study microplastics in Ganga river sediments?"
# EXAMPLE_A1 = """Here are papers on microplastics in the Ganga:
# 1. Microplastic pollution in the sediment of the Ganga River, India: Occurrence, distribution, and ecological risk assessment. K. N. Singh et al., Environmental Pollution, 2021. DOI: 10.1016/j.envpol.2021.116634
# 2. The distribution and characterisation of microplastics in air, surface water and sediment within a major river system. I. E. Napper et al., Science of the Total Environment, 2023. DOI: 10.1016/j.scitotenv.2023.166640
# 3. Characteristics and spatial distribution of microplastics in the lower Ganga River water and sediment. N. Singh et al., Marine Pollution Bulletin, 2021. DOI: 10.1016/j.marpolbul.2021.111960"""

# EXAMPLE_Q2 = "What is the effect of PM-KISAN direct cash transfers on small farmer incomes in India?"
# EXAMPLE_A2 = """PM-KISAN has been studied in several papers:
# 1. Determinants of Adoption of PM-KISAN Scheme: Empirical Evidence from Jhajjar District in Haryana. P. Kumari and S. Dahiya, Journal of Rural Development, 2022. DOI: 10.25175/jrd/2022/v41/i4/166259
# 2. Performance of cash transfer program on farmers' livelihood: evidence from PM-KISAN scheme of India. B. Ghosh et al., Frontiers in Sustainable Food Systems, 2024. DOI: 10.3389/fsufs.2024.1478795"""

# LOGO_SVG = """<svg class="cs-logo-svg" viewBox="0 0 120 92" width="104" height="80" aria-hidden="true">
#   <path d="M12 22 C28 16, 48 18, 60 30 C72 18, 92 16, 108 22 L108 68 C92 63, 72 65, 60 77 C48 65, 28 63, 12 68 Z"
#         fill="none" stroke="#9D9672" stroke-width="5.5" stroke-linejoin="round"/>
#   <path d="M60 30 L60 77" fill="none" stroke="#9D9672" stroke-width="5" stroke-linecap="round"/>
#   <path d="M22 33 C34 29, 46 31, 53 38" fill="none" stroke="#9D9672" stroke-width="3.2" stroke-linecap="round" opacity="0.8"/>
#   <path d="M98 33 C86 29, 74 31, 67 38" fill="none" stroke="#9D9672" stroke-width="3.2" stroke-linecap="round" opacity="0.8"/>
#   <circle cx="64" cy="52" r="16.5" fill="rgba(255, 250, 246, 0.88)" stroke="#B76A68" stroke-width="5.5"/>
#   <path d="M57.5 52.5 L62.5 57.5 L71.5 47.5" fill="none" stroke="#B76A68" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
#   <line x1="76.5" y1="64.5" x2="92" y2="80" stroke="#B76A68" stroke-width="7.5" stroke-linecap="round"/>
# </svg>"""

# MESH_CSS = """
# @import url('https://fonts.googleapis.com/css2?family=Newsreader:wght@600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

# :root, .dark, body, body.dark, .gradio-container, .gradio-container.dark {
#   --mesh-canvas:
#     radial-gradient(at 12% 14%, #F5CEC7 0px, transparent 52%),
#     radial-gradient(at 86% 12%, #FFC98B 0px, transparent 50%),
#     radial-gradient(at 52% 48%, #FFF6EE 0px, transparent 62%),
#     radial-gradient(at 18% 86%, #FFB284 0px, transparent 52%),
#     radial-gradient(at 88% 82%, #C6C09C 0px, transparent 54%),
#     radial-gradient(at 66% 28%, #E79796 0px, transparent 44%),
#     #FFF6EE;

#   --mesh-card:
#     radial-gradient(at 0% 0%, rgba(245, 206, 199, 0.68) 0px, transparent 55%),
#     radial-gradient(at 100% 0%, rgba(255, 201, 139, 0.56) 0px, transparent 55%),
#     radial-gradient(at 100% 100%, rgba(198, 192, 156, 0.52) 0px, transparent 58%),
#     radial-gradient(at 0% 100%, rgba(255, 178, 132, 0.42) 0px, transparent 55%),
#     #FFFDFB;

#   --mesh-panel:
#     radial-gradient(at 10% 12%, rgba(255, 201, 139, 0.46) 0px, transparent 52%),
#     radial-gradient(at 92% 18%, rgba(231, 151, 150, 0.36) 0px, transparent 52%),
#     radial-gradient(at 84% 90%, rgba(198, 192, 156, 0.48) 0px, transparent 56%),
#     radial-gradient(at 16% 88%, rgba(245, 206, 199, 0.58) 0px, transparent 54%),
#     #FFFBF7;

#   --body-background-fill: transparent !important;
#   --background-fill-primary: #FFFDFB !important;
#   --background-fill-secondary: #F9EAE3 !important;
#   --block-background-fill: #FFFDFB !important;
#   --input-background-fill: #FFFDFB !important;
#   --panel-background-fill: #FFFBF7 !important;
#   --body-text-color: #382B28 !important;
#   --block-label-text-color: #382B28 !important;
#   --block-title-text-color: #382B28 !important;
#   --border-color-primary: rgba(255, 255, 255, 0.78) !important;
#   --color-accent: #E79796 !important;
#   --button-primary-background-fill: #E79796 !important;
#   --button-primary-background-fill-hover: #FFB284 !important;
#   --button-primary-text-color: #2E211E !important;
#   --table-even-background-fill: #FFFDFB !important;
#   --table-odd-background-fill: #F9EFE9 !important;

#   --blush: #F5CEC7;
#   --rose: #E79796;
#   --peach: #FFC98B;
#   --apricot: #FFB284;
#   --sage: #C6C09C;

#   --ink: #382B28;
#   --muted: #695752;
#   --rule: rgba(198, 192, 156, 0.7);
#   --mesh-shadow: 0 12px 28px rgba(128, 86, 76, 0.14), 0 2px 6px rgba(128, 86, 76, 0.08);

#   --ok-bg: #E7E5CB;
#   --ok-fg: #454629;
#   --ok-bd: #C6C09C;

#   --warn-bg: #FFE2B8;
#   --warn-fg: #7A4B11;
#   --warn-bd: #FFC98B;

#   --fake-bg: #F7D1CB;
#   --fake-fg: #843130;
#   --fake-bd: #E79796;
# }

# html, body, gradio-app, .gradio-container, .main, .wrap {
#   background: var(--mesh-canvas) !important;
#   background-attachment: fixed !important;
#   color: var(--ink) !important;
#   font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
# }

# .gradio-container {
#   max-width: 1080px !important;
#   margin: 0 auto !important;
#   padding-top: 20px !important;
#   padding-bottom: 34px !important;
# }

# .gradio-container .column,
# .gradio-container .block,
# .gradio-container .html-container {
#   min-width: 0 !important;
#   overflow-wrap: anywhere !important;
# }

# .cs-header {
#   position: relative;
#   display: flex;
#   align-items: center;
#   gap: 20px;
#   width: 100%;
#   max-width: 1080px;
#   box-sizing: border-box;
#   background: var(--mesh-card);
#   border: 1.5px solid rgba(255, 255, 255, 0.85);
#   border-radius: 22px;
#   padding: 22px 26px;
#   margin: 0 auto 18px;
#   box-shadow: var(--mesh-shadow);
#   overflow: hidden;
# }

# .cs-header::before {
#   content: "";
#   position: absolute;
#   inset: 0 0 auto 0;
#   height: 5px;
#   background: linear-gradient(90deg, var(--sage) 0%, var(--peach) 35%, var(--apricot) 68%, var(--rose) 100%);
# }

# .cs-logo-wrap {
#   flex: 0 0 auto;
#   display: flex;
#   align-items: center;
#   justify-content: center;
#   width: auto;
#   height: auto;
#   padding: 0;
#   border-radius: 0;
#   background: transparent;
#   border: none;
#   box-shadow: none;
# }

# .cs-logo-svg {
#   display: block;
#   width: clamp(76px, 9.5vw, 104px);
#   height: auto;
#   filter: drop-shadow(0 4px 10px rgba(132, 49, 48, 0.16));
# }

# .cs-header-copy {
#   min-width: 0;
# }

# .cs-title {
#   font-family: 'Newsreader', Georgia, serif !important;
#   font-size: clamp(30px, 3.8vw, 42px) !important;
#   font-weight: 700 !important;
#   font-style: normal !important;
#   line-height: 1.12 !important;
#   color: var(--ink) !important;
#   margin: 0 0 6px !important;
#   letter-spacing: -0.01em;
# }

# .cs-sub {
#   margin: 0 !important;
#   color: var(--muted) !important;
#   font-size: 15px !important;
#   line-height: 1.48 !important;
# }

# .gradio-container .tab-nav {
#   border-bottom: 1.5px solid rgba(255, 255, 255, 0.72) !important;
#   gap: 10px !important;
#   margin-bottom: 16px !important;
# }

# .gradio-container .tab-nav button {
#   font-family: 'Plus Jakarta Sans', sans-serif !important;
#   font-weight: 600 !important;
#   color: var(--muted) !important;
#   background: rgba(255, 253, 251, 0.68) !important;
#   border: 1.5px solid rgba(255, 255, 255, 0.78) !important;
#   border-bottom: 3px solid transparent !important;
#   border-radius: 14px 14px 0 0 !important;
#   padding: 10px 18px !important;
# }

# .gradio-container .tab-nav button.selected {
#   color: #843130 !important;
#   background: var(--mesh-card) !important;
#   border-color: rgba(255, 255, 255, 0.92) !important;
#   border-bottom: 3px solid var(--rose) !important;
# }

# .cs-form-panel {
#   background: var(--mesh-panel) !important;
#   border: 1.5px solid rgba(255, 255, 255, 0.85) !important;
#   outline: none !important;
#   border-radius: 22px !important;
#   padding: 22px !important;
#   box-shadow: var(--mesh-shadow) !important;
#   margin-bottom: 16px !important;
# }

# .cs-form-panel .block {
#   background: transparent !important;
#   border: none !important;
#   box-shadow: none !important;
#   padding: 0 !important;
#   margin-bottom: 14px !important;
# }

# .cs-form-panel label span,
# .cs-form-panel .block-label {
#   background: linear-gradient(120deg, var(--peach) 0%, var(--blush) 100%) !important;
#   color: #382B28 !important;
#   font-weight: 700 !important;
#   font-size: 13px !important;
#   padding: 4px 14px !important;
#   border-radius: 999px !important;
#   border: 1px solid rgba(255, 255, 255, 0.82) !important;
#   display: inline-block !important;
#   margin-bottom: 6px !important;
# }

# .cs-form-panel textarea,
# .cs-form-panel input[type="text"] {
#   background: rgba(255, 253, 251, 0.92) !important;
#   color: var(--ink) !important;
#   border: 1.5px solid rgba(231, 151, 150, 0.45) !important;
#   border-radius: 14px !important;
#   font-size: 14.5px !important;
#   padding: 12px 14px !important;
# }

# .cs-form-panel textarea:focus,
# .cs-form-panel input[type="text"]:focus {
#   border-color: var(--rose) !important;
#   box-shadow: 0 0 0 3px rgba(255, 178, 132, 0.35) !important;
#   outline: none !important;
# }

# .gradio-container button.primary {
#   background:
#     radial-gradient(at 15% 20%, var(--peach) 0px, transparent 58%),
#     radial-gradient(at 88% 85%, var(--apricot) 0px, transparent 60%),
#     linear-gradient(115deg, var(--rose) 0%, var(--apricot) 100%) !important;
#   color: #2E211E !important;
#   border: 1.5px solid rgba(255, 255, 255, 0.85) !important;
#   border-radius: 14px !important;
#   font-weight: 700 !important;
#   font-size: 15px !important;
#   padding: 13px 20px !important;
#   width: 100% !important;
#   box-shadow: 0 10px 22px rgba(183, 106, 104, 0.26) !important;
# }

# .gradio-container button.primary:hover {
#   background:
#     radial-gradient(at 20% 80%, var(--rose) 0px, transparent 58%),
#     radial-gradient(at 85% 20%, var(--sage) 0px, transparent 55%),
#     linear-gradient(115deg, var(--apricot) 0%, var(--peach) 100%) !important;
#   color: #2E211E !important;
# }

# .gradio-container .examples-table,
# .gradio-container .examples-table table,
# .gradio-container .examples-table .table-wrap,
# .gradio-container [data-testid="examples"] table,
# .gradio-container .gradio-examples table {
#   background: var(--mesh-card) !important;
#   color: var(--ink) !important;
#   border: 1.5px solid rgba(255, 255, 255, 0.85) !important;
#   border-radius: 16px !important;
#   box-shadow: var(--mesh-shadow) !important;
#   overflow: hidden !important;
# }

# .gradio-container .examples-table tbody tr,
# .gradio-container .examples-table tbody tr td,
# .gradio-container .examples-table .gallery-item,
# .gradio-container [data-testid="examples"] tbody tr,
# .gradio-container [data-testid="examples"] tbody tr td {
#   background: rgba(255, 253, 251, 0.72) !important;
#   color: var(--ink) !important;
#   border-bottom: 1px solid rgba(198, 192, 156, 0.45) !important;
# }

# .gradio-container .examples-table tbody tr:hover,
# .gradio-container .examples-table tbody tr:hover td,
# .gradio-container .examples-table tbody tr td:hover,
# .gradio-container .examples-table .gallery-item:hover,
# .gradio-container [data-testid="examples"] tbody tr:hover,
# .gradio-container [data-testid="examples"] tbody tr:hover td,
# .gradio-container [data-testid="examples"] button:hover {
#   background: rgba(198, 192, 156, 0.82) !important;
#   background-color: rgba(198, 192, 156, 0.82) !important;
#   color: #2E211E !important;
# }

# .gradio-container .examples-table tbody tr:hover *,
# .gradio-container .examples-table .gallery-item:hover *,
# .gradio-container [data-testid="examples"] tbody tr:hover *,
# .gradio-container [data-testid="examples"] button:hover * {
#   color: #2E211E !important;
# }

# .cs-summary {
#   background: var(--mesh-card);
#   border: 1.5px solid rgba(255, 255, 255, 0.85);
#   border-radius: 18px;
#   padding: 16px 22px;
#   margin-bottom: 14px;
#   display: flex;
#   flex-wrap: wrap;
#   align-items: center;
#   justify-content: space-between;
#   gap: 10px;
#   box-shadow: var(--mesh-shadow);
# }

# .cs-summary-total { font-family: 'Newsreader', Georgia, serif; font-size: 20px; font-weight: 700; color: var(--ink); }
# .cs-badges { display: flex; flex-wrap: wrap; gap: 8px; }

# .cs-badge {
#   display: inline-flex;
#   align-items: center;
#   gap: 6px;
#   padding: 5px 13px;
#   border-radius: 999px;
#   font-size: 13px;
#   font-weight: 700;
#   border: 1px solid rgba(255, 255, 255, 0.72);
# }

# .verdict-verified { background: var(--ok-bg); color: var(--ok-fg); border-color: var(--ok-bd); }
# .verdict-warn { background: var(--warn-bg); color: var(--warn-fg); border-color: var(--warn-bd); }
# .verdict-fake { background: var(--fake-bg); color: var(--fake-fg); border-color: var(--fake-bd); }

# .cs-card {
#   background: var(--mesh-card);
#   border: 1.5px solid rgba(255, 255, 255, 0.85);
#   border-left: 6px solid var(--sage);
#   border-radius: 20px;
#   padding: 18px 22px;
#   margin-bottom: 14px;
#   box-shadow: var(--mesh-shadow);
# }

# .cs-card-top {
#   display: flex;
#   flex-wrap: wrap;
#   align-items: center;
#   justify-content: space-between;
#   gap: 8px;
#   margin-bottom: 10px;
#   padding-bottom: 9px;
#   border-bottom: 1px dashed var(--rule);
# }

# .cs-index { font-size: 12px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); }
# .cs-card-title { font-family: 'Newsreader', Georgia, serif; font-size: 19px; font-weight: 600; line-height: 1.3; color: var(--ink); margin: 0 0 10px; }
# .cs-rows { display: grid; gap: 6px; font-size: 14px; line-height: 1.48; }
# .cs-label { font-weight: 700; color: var(--muted); margin-right: 4px; }

# .cs-quote {
#   margin-top: 12px;
#   padding: 12px 16px;
#   background:
#     radial-gradient(at 0% 0%, rgba(245, 206, 199, 0.85) 0px, transparent 65%),
#     radial-gradient(at 100% 100%, rgba(255, 201, 139, 0.55) 0px, transparent 65%),
#     #FFF7F2;
#   border-left: 4px solid var(--rose);
#   border-radius: 0 12px 12px 0;
#   font-size: 14px;
#   color: var(--ink);
# }

# .cs-link { color: #843130; font-weight: 600; text-decoration: underline; word-break: break-all; }

# .cs-notice, .cs-grounded {
#   background: var(--mesh-card);
#   border: 1.5px solid rgba(255, 255, 255, 0.85);
#   border-radius: 20px;
#   padding: 18px 22px;
#   color: var(--ink);
#   font-size: 14.5px;
#   box-shadow: var(--mesh-shadow);
# }

# .cs-grounded h3 { font-family: 'Newsreader', Georgia, serif; font-size: 20px; margin: 0 0 10px; }
# .cs-grounded ol { padding-left: 20px; margin: 8px 0 14px; }
# .cs-grounded li { margin-bottom: 8px; line-height: 1.48; }

# .cs-footer {
#   margin-top: 16px;
#   padding: 13px 18px;
#   background: var(--mesh-panel);
#   border: 1.5px solid rgba(255, 255, 255, 0.78);
#   border-radius: 14px;
#   color: var(--muted);
#   font-size: 13px;
#   text-align: center;
# }

# @media (max-width: 640px) {
#   .cs-header { flex-direction: column; align-items: flex-start; gap: 12px; padding: 18px; }
# }
# """

# HEAD_STYLE = f"<style>{MESH_CSS}</style>"

# DISCLAIMER_HTML = (
#     '<div class="cs-footer">'
#     "This tool helps you check; it is not a final judgement. "
#     "Journals missing from the databases appear as 'check manually'."
#     "</div>"
# )


# def _esc(val):
#     return html.escape(str(val or ""))


# def _verdict_badge(verdict):
#     meta = VERDICT_META.get(
#         verdict, {"icon": "•", "label": verdict or "Unknown", "cls": "verdict-warn"}
#     )
#     return (
#         f'<span class="cs-badge {meta["cls"]}">'
#         f'{_esc(meta["icon"])} {_esc(meta["label"])}</span>'
#     )


# def _render_notice(message, is_error=False):
#     border = "border-left: 6px solid var(--fake-fg);" if is_error else ""
#     return f'<div class="cs-notice" style="{border}">{_esc(message)}</div>'


# def render(results):
#     if not results:
#         return _render_notice(
#             "No citations were found in that text. Paste an answer that includes its references."
#         )

#     counts = {}
#     for r in results:
#         v = r["verdict"]
#         counts[v] = counts.get(v, 0) + 1

#     badges_html = "".join(
#         f'<span class="cs-badge {VERDICT_META.get(k, {"cls": "verdict-warn"})["cls"]}">'
#         f'{_esc(VERDICT_META.get(k, {"icon": "•"})["icon"])} {v} {_esc(k)}</span>'
#         for k, v in counts.items()
#     )

#     parts = [
#         '<div class="cs-summary">',
#         f'<div class="cs-summary-total">{len(results)} citation(s) checked</div>',
#         f'<div class="cs-badges">{badges_html}</div>',
#         "</div>",
#     ]

#     for i, r in enumerate(results, 1):
#         rows = []
#         if r.get("problems"):
#             rows.append(
#                 f'<div class="cs-row"><span class="cs-label">Why:</span> '
#                 f'{_esc("; ".join(r["problems"]))}</div>'
#             )

#         rec = r.get("rec")
#         if rec:
#             rows.append(
#                 f'<div class="cs-row"><span class="cs-label">Official record ({_esc(rec["source"])}):</span> '
#                 f'{_esc(rec["title"])} ({_esc(rec["year"])}, {_esc(rec["journal"])})</div>'
#             )

#         if r.get("fix"):
#             doi = _esc(r["fix"])
#             link = f"https://doi.org/{doi}"
#             if r.get("doi_rec"):
#                 rows.append(
#                     f'<div class="cs-row"><span class="cs-label">The DOI you gave opens:</span> '
#                     f'{_esc(r["doi_rec"]["title"])}</div>'
#                 )
#                 rows.append(
#                     f'<div class="cs-row"><span class="cs-label">A paper with your title exists, DOI:</span> '
#                     f'<a class="cs-link" href="{link}" target="_blank" rel="noopener">{doi}</a></div>'
#                 )
#             else:
#                 rows.append(
#                     f'<div class="cs-row"><span class="cs-label">Corrected DOI:</span> '
#                     f'<a class="cs-link" href="{link}" target="_blank" rel="noopener">{doi}</a></div>'
#                 )

#         if r["label"] != "cannot_tell" or r.get("note"):
#             rel_text = RELEVANCE.get(r["label"], r["label"])
#             reason = f". {r['reason']}" if r.get("reason") else ""
#             rows.append(
#                 f'<div class="cs-row"><span class="cs-label">Does it answer your question?</span> '
#                 f'{_esc(rel_text + reason)}</div>'
#             )
#         else:
#             rows.append(
#                 '<div class="cs-row"><span class="cs-label">Does it answer your question?</span> '
#                 "Not checked (no abstract available)</div>"
#             )

#         if r.get("note"):
#             rows.append(f'<div class="cs-row">{_esc(r["note"])}</div>')

#         quote_html = ""
#         if r.get("explanation"):
#             quote_html = f'<div class="cs-quote">{_esc(r["explanation"])}</div>'

#         parts.append(
#             '<article class="cs-card">'
#             '<div class="cs-card-top">'
#             f'<span class="cs-index">Reference #{i}</span>'
#             f'{_verdict_badge(r["verdict"])}'
#             "</div>"
#             f'<h3 class="cs-card-title">{_esc(r["title"])}</h3>'
#             f'<div class="cs-rows">{"".join(rows)}</div>'
#             f"{quote_html}"
#             "</article>"
#         )

#     parts.append(DISCLAIMER_HTML)
#     return "\n".join(parts)


# def check(question, answer):
#     if not (answer or "").strip():
#         return _render_notice("Paste a chatbot answer that includes references.")
#     try:
#         return render(verifier.verify_answer((question or "").strip(), answer))
#     except llm.LLMError as e:
#         return _render_notice(f"⚠️ {e}", is_error=True)
#     except requests.RequestException:
#         return _render_notice(
#             "⚠️ Could not reach the scholarly databases. Please try again in a minute.",
#             is_error=True,
#         )


# def fix(question):
#     if not (question or "").strip():
#         return _render_notice("Type a question first.")
#     try:
#         g = verifier.grounded_answer(question.strip())
#     except llm.LLMError as e:
#         return _render_notice(f"⚠️ {e}", is_error=True)
#     except requests.RequestException:
#         return _render_notice(
#             "⚠️ Could not reach the scholarly databases. Please try again in a minute.",
#             is_error=True,
#         )

#     parts = [
#         '<div class="cs-grounded">',
#         "<h3>Answer using only papers retrieved from the database</h3>",
#         f"<p>{_esc(g['answer']).replace(chr(10), '<br>')}</p>",
#     ]
#     if g.get("sources"):
#         parts.append("<h3>Sources</h3><ol>")
#         for s in g["sources"]:
#             link = html.escape(str(s["link"]), quote=True)
#             parts.append(
#                 f"<li><strong>{_esc(s['title'])}</strong> "
#                 f"({_esc(s['year'])}, {_esc(s['journal'])}) — "
#                 f'<a class="cs-link" href="{link}" target="_blank" rel="noopener">DOI link</a></li>'
#             )
#         parts.append("</ol>")
#         parts.append(
#             '<div class="cs-quote">Every source above is a real record from the database, '
#             "so the chatbot cannot cite a paper that does not exist. "
#             "Check that each source truly supports the sentence it is attached to.</div>"
#         )
#     parts.append("</div>")
#     parts.append(DISCLAIMER_HTML)
#     return "\n".join(parts)


# with gr.Blocks(title="CiteSure AI", theme=gr.themes.Base(), head=HEAD_STYLE) as demo:
#     gr.HTML(
#         '<header class="cs-header">'
#         f'<div class="cs-logo-wrap">{LOGO_SVG}</div>'
#         '<div class="cs-header-copy">'
#         '<h1 class="cs-title">CiteSure AI</h1>'
#         '<p class="cs-sub">'
#         "Paste a chatbot's answer with its references. The databases (Crossref, OpenAlex) decide whether each "
#         "paper exists; the LLM only reads abstracts and explains."
#         "</p>"
#         "</div>"
#         "</header>"
#     )

#     with gr.Tabs():
#         with gr.Tab("Check a chatbot answer"):
#             with gr.Column(elem_classes=["cs-form-panel"]):
#                 q = gr.Textbox(
#                     label="Your question",
#                     placeholder="What did you ask the chatbot?",
#                 )
#                 a = gr.Textbox(
#                     label="Chatbot answer (with its references)",
#                     lines=8,
#                     placeholder="Paste the chatbot's answer and numbered/DOI references here...",
#                 )
#                 btn = gr.Button("Check citations", variant="primary")
#             gr.Examples(
#                 examples=[[EXAMPLE_Q1, EXAMPLE_A1], [EXAMPLE_Q2, EXAMPLE_A2]],
#                 inputs=[q, a],
#                 label="Try an example",
#             )
#             out = gr.HTML(
#                 value=_render_notice(
#                     "Run a check (or click an example) to see the summary and per-reference cards."
#                 )
#             )
#             btn.click(
#                 fn=lambda: _render_notice("Checking citations against Crossref & OpenAlex…"),
#                 outputs=out,
#             ).then(check, [q, a], out)

#         with gr.Tab("Answer from real papers"):
#             with gr.Column(elem_classes=["cs-form-panel"]):
#                 q2 = gr.Textbox(
#                     label="Your question",
#                     placeholder="e.g. effect of UPI on street vendor income in India",
#                 )
#                 btn2 = gr.Button("Answer using retrieved papers only", variant="primary")
#             out2 = gr.HTML(
#                 value=_render_notice(
#                     "Ask a question to generate an answer grounded in retrieved database records."
#                 )
#             )
#             btn2.click(
#                 fn=lambda: _render_notice("Retrieving papers and drafting a grounded answer…"),
#                 outputs=out2,
#             ).then(fix, q2, out2)

# if __name__ == "__main__":
#     demo.launch()


# frutiger aero (2751-6304) --------------
# """app.py - web interface (Gradio) for CiteSure AI.

# Run:   python app.py      then open the link it prints (inside Google Colab it appears below the cell).
# Needs: GROQ_API_KEY (or GEMINI_API_KEY with LLM_PROVIDER=gemini). See README.md.
# """
# import html

# import gradio as gr
# import requests

# import llm
# import verifier

# VERDICT_META = {
#     "Verified": {"icon": "✅", "label": "Verified", "cls": "verdict-verified"},
#     "Needs human check": {"icon": "⚠️", "label": "Needs human check", "cls": "verdict-warn"},
#     "Likely fabricated": {"icon": "❌", "label": "Likely fabricated", "cls": "verdict-fake"},
#     "Error": {"icon": "⚠️", "label": "Error", "cls": "verdict-warn"},
# }

# RELEVANCE = {
#     "supports": "Supports what you asked about",
#     "partly": "Only partly answers what you asked about",
#     "does_not_address": "Does not appear to answer what you asked about",
#     "cannot_tell": "Not checked (no abstract available)",
# }

# EXAMPLE_Q1 = "Which papers study microplastics in Ganga river sediments?"
# EXAMPLE_A1 = """Here are papers on microplastics in the Ganga:
# 1. Microplastic pollution in the sediment of the Ganga River, India: Occurrence, distribution, and ecological risk assessment. K. N. Singh et al., Environmental Pollution, 2021. DOI: 10.1016/j.envpol.2021.116634
# 2. The distribution and characterisation of microplastics in air, surface water and sediment within a major river system. I. E. Napper et al., Science of the Total Environment, 2023. DOI: 10.1016/j.scitotenv.2023.166640
# 3. Characteristics and spatial distribution of microplastics in the lower Ganga River water and sediment. N. Singh et al., Marine Pollution Bulletin, 2021. DOI: 10.1016/j.marpolbul.2021.111960"""

# EXAMPLE_Q2 = "What is the effect of PM-KISAN direct cash transfers on small farmer incomes in India?"
# EXAMPLE_A2 = """PM-KISAN has been studied in several papers:
# 1. Determinants of Adoption of PM-KISAN Scheme: Empirical Evidence from Jhajjar District in Haryana. P. Kumari and S. Dahiya, Journal of Rural Development, 2022. DOI: 10.25175/jrd/2022/v41/i4/166259
# 2. Performance of cash transfer program on farmers' livelihood: evidence from PM-KISAN scheme of India. B. Ghosh et al., Frontiers in Sustainable Food Systems, 2024. DOI: 10.3389/fsufs.2024.1478795"""

# LOGO_SVG = """<svg class="cs-logo-svg" viewBox="0 0 120 92" width="104" height="80" aria-hidden="true">
#   <path d="M12 22 C28 16, 48 18, 60 30 C72 18, 92 16, 108 22 L108 68 C92 63, 72 65, 60 77 C48 65, 28 63, 12 68 Z"
#         fill="none" stroke="#9D9672" stroke-width="5.5" stroke-linejoin="round"/>
#   <path d="M60 30 L60 77" fill="none" stroke="#9D9672" stroke-width="5" stroke-linecap="round"/>
#   <path d="M22 33 C34 29, 46 31, 53 38" fill="none" stroke="#9D9672" stroke-width="3.2" stroke-linecap="round" opacity="0.8"/>
#   <path d="M98 33 C86 29, 74 31, 67 38" fill="none" stroke="#9D9672" stroke-width="3.2" stroke-linecap="round" opacity="0.8"/>
#   <circle cx="64" cy="52" r="16.5" fill="rgba(255, 252, 248, 0.88)" stroke="#B76A68" stroke-width="5.5"/>
#   <path d="M57.5 52.5 L62.5 57.5 L71.5 47.5" fill="none" stroke="#B76A68" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
#   <line x1="76.5" y1="64.5" x2="92" y2="80" stroke="#B76A68" stroke-width="7.5" stroke-linecap="round"/>
# </svg>"""

# AERO_CSS = """
# @import url('https://fonts.googleapis.com/css2?family=Newsreader:wght@600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

# :root, .dark, body, body.dark, .gradio-container, .gradio-container.dark {
#   --aero-glass: linear-gradient(
#     180deg,
#     rgba(255, 255, 255, 0.86) 0%,
#     rgba(255, 248, 242, 0.64) 48%,
#     rgba(245, 206, 199, 0.50) 100%
#   );
#   --aero-glass-card: linear-gradient(
#     180deg,
#     rgba(255, 255, 255, 0.88) 0%,
#     rgba(255, 250, 245, 0.72) 55%,
#     rgba(255, 232, 212, 0.52) 100%
#   );
#   --aero-border: rgba(255, 255, 255, 0.92);
#   --aero-outline: rgba(154, 118, 108, 0.34);
#   --aero-shadow:
#     0 14px 30px rgba(124, 84, 74, 0.16),
#     0 3px 8px rgba(124, 84, 74, 0.10),
#     inset 0 2px 0 rgba(255, 255, 255, 0.96),
#     inset 0 -1px 0 rgba(255, 255, 255, 0.65);

#   --body-background-fill: transparent !important;
#   --background-fill-primary: rgba(255, 252, 248, 0.72) !important;
#   --background-fill-secondary: rgba(245, 206, 199, 0.45) !important;
#   --block-background-fill: rgba(255, 252, 248, 0.72) !important;
#   --input-background-fill: rgba(255, 255, 255, 0.86) !important;
#   --panel-background-fill: rgba(255, 252, 248, 0.72) !important;
#   --body-text-color: #382B28 !important;
#   --block-label-text-color: #382B28 !important;
#   --block-title-text-color: #382B28 !important;
#   --border-color-primary: rgba(255, 255, 255, 0.9) !important;
#   --color-accent: #E79796 !important;
#   --button-primary-background-fill: #E79796 !important;
#   --button-primary-background-fill-hover: #FFB284 !important;
#   --button-primary-text-color: #2E211E !important;
#   --table-even-background-fill: rgba(255, 255, 255, 0.72) !important;
#   --table-odd-background-fill: rgba(245, 206, 199, 0.34) !important;

#   --blush: #F5CEC7;
#   --rose: #E79796;
#   --peach: #FFC98B;
#   --apricot: #FFB284;
#   --sage: #C6C09C;

#   --ink: #382B28;
#   --muted: #695752;
#   --rule: rgba(198, 192, 156, 0.65);

#   --ok-bg: linear-gradient(180deg, rgba(255, 255, 255, 0.88) 0%, #E3E0BF 52%, #C6C09C 100%);
#   --ok-fg: #3C3D22;
#   --ok-bd: #9D9672;

#   --warn-bg: linear-gradient(180deg, rgba(255, 255, 255, 0.88) 0%, #FFE6C2 52%, #FFC98B 100%);
#   --warn-fg: #6D420E;
#   --warn-bd: #D9A25B;

#   --fake-bg: linear-gradient(180deg, rgba(255, 255, 255, 0.88) 0%, #FAD6D0 52%, #E79796 100%);
#   --fake-fg: #7A2827;
#   --fake-bd: #C47674;
# }

# html, body, gradio-app, .gradio-container, .main, .wrap {
#   background:
#     radial-gradient(ellipse at 18% 8%, rgba(255, 255, 255, 0.92) 0%, transparent 46%),
#     radial-gradient(circle at 82% 16%, rgba(255, 201, 139, 0.88) 0%, transparent 44%),
#     radial-gradient(circle at 12% 76%, rgba(245, 206, 199, 0.92) 0%, transparent 48%),
#     radial-gradient(circle at 86% 82%, rgba(198, 192, 156, 0.88) 0%, transparent 50%),
#     radial-gradient(circle at 52% 46%, rgba(255, 178, 132, 0.45) 0%, transparent 56%),
#     linear-gradient(160deg, #FFF7F0 0%, #F5CEC7 42%, #FFC98B 76%, #C6C09C 100%) !important;
#   background-attachment: fixed !important;
#   color: var(--ink) !important;
#   font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
# }

# .gradio-container {
#   max-width: 1080px !important;
#   margin: 0 auto !important;
#   padding-top: 22px !important;
#   padding-bottom: 34px !important;
# }

# .gradio-container .column,
# .gradio-container .block,
# .gradio-container .html-container {
#   min-width: 0 !important;
#   overflow-wrap: anywhere !important;
# }

# /* Glossy Aero Glass Header */
# .cs-header {
#   position: relative;
#   display: flex;
#   align-items: center;
#   gap: 20px;
#   width: 100%;
#   box-sizing: border-box;
#   background: var(--aero-glass);
#   backdrop-filter: blur(20px) saturate(155%);
#   -webkit-backdrop-filter: blur(20px) saturate(155%);
#   border: 1.5px solid var(--aero-border);
#   outline: 1px solid var(--aero-outline);
#   border-radius: 22px;
#   padding: 22px 26px;
#   margin: 0 auto 18px;
#   box-shadow: var(--aero-shadow);
#   overflow: hidden;
# }

# .cs-header::before {
#   content: "";
#   position: absolute;
#   inset: 0 0 auto 0;
#   height: 46%;
#   background: linear-gradient(180deg, rgba(255, 255, 255, 0.65) 0%, rgba(255, 255, 255, 0.08) 100%);
#   border-radius: 22px 22px 50% 50% / 22px 22px 22px 22px;
#   pointer-events: none;
# }

# .cs-logo-wrap {
#   position: relative;
#   z-index: 1;
#   flex: 0 0 auto;
#   display: flex;
#   align-items: center;
#   justify-content: center;
#   width: auto;
#   height: auto;
#   padding: 0;
#   background: transparent;
#   border: none;
# }

# .cs-logo-svg {
#   display: block;
#   width: clamp(76px, 9.5vw, 104px);
#   height: auto;
#   filter: drop-shadow(0 6px 10px rgba(132, 49, 48, 0.22));
# }

# .cs-header-copy {
#   position: relative;
#   z-index: 1;
#   min-width: 0;
# }

# .cs-title {
#   font-family: 'Newsreader', Georgia, serif !important;
#   font-size: clamp(30px, 3.8vw, 42px) !important;
#   font-weight: 700 !important;
#   line-height: 1.12 !important;
#   color: var(--ink) !important;
#   text-shadow: 0 1px 0 rgba(255, 255, 255, 0.92) !important;
#   margin: 0 0 6px !important;
#   letter-spacing: -0.01em;
# }

# .cs-sub {
#   margin: 0 !important;
#   color: var(--muted) !important;
#   font-size: 15px !important;
#   line-height: 1.48 !important;
# }

# /* Aero Gel Tabs */
# .gradio-container .tab-nav {
#   border-bottom: none !important;
#   gap: 10px !important;
#   margin-bottom: 14px !important;
# }

# .gradio-container .tab-nav button {
#   font-family: 'Plus Jakarta Sans', sans-serif !important;
#   font-weight: 600 !important;
#   color: var(--ink) !important;
#   background: linear-gradient(180deg, rgba(255, 255, 255, 0.85) 0%, rgba(255, 246, 240, 0.55) 50%, rgba(245, 206, 199, 0.45) 100%) !important;
#   backdrop-filter: blur(12px) !important;
#   border: 1.5px solid rgba(255, 255, 255, 0.9) !important;
#   border-radius: 999px !important;
#   padding: 9px 18px !important;
#   box-shadow: 0 4px 12px rgba(124, 84, 74, 0.12), inset 0 1px 0 rgba(255, 255, 255, 0.95) !important;
# }

# .gradio-container .tab-nav button.selected {
#   color: #2E211E !important;
#   font-weight: 700 !important;
#   background: linear-gradient(180deg, #FFFFFF 0%, #FFE0B8 48%, var(--peach) 51%, var(--apricot) 100%) !important;
#   border-color: #FFFFFF !important;
#   box-shadow: 0 6px 16px rgba(183, 106, 104, 0.22), inset 0 2px 0 rgba(255, 255, 255, 0.95) !important;
# }

# /* Aero Glass Form Panel */
# .cs-form-panel {
#   background: var(--aero-glass) !important;
#   backdrop-filter: blur(18px) saturate(150%) !important;
#   -webkit-backdrop-filter: blur(18px) saturate(150%) !important;
#   border: 1.5px solid var(--aero-border) !important;
#   outline: 1px solid var(--aero-outline) !important;
#   border-radius: 22px !important;
#   padding: 22px !important;
#   box-shadow: var(--aero-shadow) !important;
#   margin-bottom: 16px !important;
# }

# .cs-form-panel .block {
#   background: transparent !important;
#   border: none !important;
#   box-shadow: none !important;
#   padding: 0 !important;
#   margin-bottom: 14px !important;
# }

# /* Glossy Gel Label Chips */
# .cs-form-panel label span,
# .cs-form-panel .block-label {
#   background: linear-gradient(180deg, #FFF7EB 0%, #FFE0B5 49%, var(--peach) 52%, var(--apricot) 100%) !important;
#   color: #382B28 !important;
#   font-weight: 700 !important;
#   font-size: 12.5px !important;
#   padding: 4px 13px !important;
#   border-radius: 999px !important;
#   border: 1px solid rgba(255, 255, 255, 0.92) !important;
#   box-shadow: 0 2px 6px rgba(154, 102, 62, 0.16), inset 0 1px 0 rgba(255, 255, 255, 0.95) !important;
#   display: inline-block !important;
#   margin-bottom: 6px !important;
# }

# .cs-form-panel textarea,
# .cs-form-panel input[type="text"] {
#   background: rgba(255, 255, 255, 0.88) !important;
#   backdrop-filter: blur(8px) !important;
#   color: var(--ink) !important;
#   border: 1.5px solid rgba(255, 255, 255, 0.95) !important;
#   border-radius: 14px !important;
#   font-size: 14.5px !important;
#   padding: 12px 14px !important;
#   box-shadow: inset 0 2px 5px rgba(124, 84, 74, 0.10), 0 1px 0 rgba(255, 255, 255, 0.9) !important;
# }

# .cs-form-panel textarea:focus,
# .cs-form-panel input[type="text"]:focus {
#   border-color: var(--apricot) !important;
#   box-shadow: 0 0 0 3px rgba(255, 201, 139, 0.45), inset 0 2px 5px rgba(124, 84, 74, 0.08) !important;
#   outline: none !important;
# }

# /* Signature Aero Two-Tone Gel Button */
# .gradio-container button.primary {
#   background: linear-gradient(180deg, #FFE8E4 0%, #F5B8B4 48%, #E79796 51%, #FFB284 100%) !important;
#   color: #2E211E !important;
#   border: 1.5px solid rgba(255, 255, 255, 0.95) !important;
#   border-radius: 999px !important;
#   font-weight: 700 !important;
#   font-size: 15px !important;
#   padding: 13px 20px !important;
#   width: 100% !important;
#   text-shadow: 0 1px 0 rgba(255, 255, 255, 0.65) !important;
#   box-shadow:
#     0 8px 20px rgba(183, 106, 104, 0.30),
#     inset 0 2px 0 rgba(255, 255, 255, 0.90),
#     inset 0 -2px 4px rgba(132, 49, 48, 0.18) !important;
# }

# .gradio-container button.primary:hover {
#   background: linear-gradient(180deg, #FFF6E8 0%, #FFD5A2 48%, #FFB284 51%, #E79796 100%) !important;
#   color: #2E211E !important;
# }

# .gradio-container button.primary:active {
#   transform: translateY(1px);
#   box-shadow: 0 3px 10px rgba(183, 106, 104, 0.22), inset 0 2px 6px rgba(132, 49, 48, 0.22) !important;
# }

# /* Aero Examples Glass Table */
# .gradio-container .examples-table,
# .gradio-container .examples-table table,
# .gradio-container .examples-table .table-wrap,
# .gradio-container [data-testid="examples"] table,
# .gradio-container .gradio-examples table {
#   background: var(--aero-glass-card) !important;
#   backdrop-filter: blur(14px) !important;
#   color: var(--ink) !important;
#   border: 1.5px solid var(--aero-border) !important;
#   border-radius: 16px !important;
#   box-shadow: var(--aero-shadow) !important;
#   overflow: hidden !important;
# }

# .gradio-container .examples-table tbody tr,
# .gradio-container .examples-table tbody tr td,
# .gradio-container .examples-table .gallery-item,
# .gradio-container [data-testid="examples"] tbody tr,
# .gradio-container [data-testid="examples"] tbody tr td {
#   background: rgba(255, 255, 255, 0.56) !important;
#   color: var(--ink) !important;
#   border-bottom: 1px solid rgba(255, 255, 255, 0.7) !important;
# }

# .gradio-container .examples-table tbody tr:hover,
# .gradio-container .examples-table tbody tr:hover td,
# .gradio-container .examples-table tbody tr td:hover,
# .gradio-container .examples-table .gallery-item:hover,
# .gradio-container [data-testid="examples"] tbody tr:hover,
# .gradio-container [data-testid="examples"] tbody tr:hover td,
# .gradio-container [data-testid="examples"] button:hover {
#   background: rgba(198, 192, 156, 0.85) !important;
#   background-color: rgba(198, 192, 156, 0.85) !important;
#   color: #2E211E !important;
# }

# .gradio-container .examples-table tbody tr:hover *,
# .gradio-container .examples-table .gallery-item:hover *,
# .gradio-container [data-testid="examples"] tbody tr:hover *,
# .gradio-container [data-testid="examples"] button:hover * {
#   color: #2E211E !important;
# }

# .cs-summary {
#   background: var(--aero-glass-card);
#   backdrop-filter: blur(16px) saturate(145%);
#   -webkit-backdrop-filter: blur(16px) saturate(145%);
#   border: 1.5px solid var(--aero-border);
#   outline: 1px solid var(--aero-outline);
#   border-radius: 18px;
#   padding: 15px 22px;
#   margin-bottom: 14px;
#   display: flex;
#   flex-wrap: wrap;
#   align-items: center;
#   justify-content: space-between;
#   gap: 10px;
#   box-shadow: var(--aero-shadow);
# }

# .cs-summary-total { font-family: 'Newsreader', Georgia, serif; font-size: 20px; font-weight: 700; color: var(--ink); }
# .cs-badges { display: flex; flex-wrap: wrap; gap: 8px; }

# .cs-badge {
#   display: inline-flex;
#   align-items: center;
#   gap: 6px;
#   padding: 4px 13px;
#   border-radius: 999px;
#   font-size: 13px;
#   font-weight: 700;
#   border: 1px solid transparent;
#   box-shadow: 0 2px 6px rgba(124, 84, 74, 0.14), inset 0 1px 0 rgba(255, 255, 255, 0.85);
# }

# .verdict-verified { background: var(--ok-bg); color: var(--ok-fg); border-color: var(--ok-bd); }
# .verdict-warn { background: var(--warn-bg); color: var(--warn-fg); border-color: var(--warn-bd); }
# .verdict-fake { background: var(--fake-bg); color: var(--fake-fg); border-color: var(--fake-bd); }

# .cs-card {
#   position: relative;
#   background: var(--aero-glass-card);
#   backdrop-filter: blur(16px) saturate(145%);
#   -webkit-backdrop-filter: blur(16px) saturate(145%);
#   border: 1.5px solid var(--aero-border);
#   outline: 1px solid var(--aero-outline);
#   border-left: 6px solid var(--sage);
#   border-radius: 20px;
#   padding: 18px 22px;
#   margin-bottom: 14px;
#   box-shadow: var(--aero-shadow);
#   overflow: hidden;
# }

# .cs-card-top {
#   display: flex;
#   flex-wrap: wrap;
#   align-items: center;
#   justify-content: space-between;
#   gap: 8px;
#   margin-bottom: 10px;
#   padding-bottom: 8px;
#   border-bottom: 1px dashed var(--rule);
# }

# .cs-index { font-size: 12px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); }
# .cs-card-title { font-family: 'Newsreader', Georgia, serif; font-size: 19px; font-weight: 600; line-height: 1.3; color: var(--ink); margin: 0 0 10px; }
# .cs-rows { display: grid; gap: 6px; font-size: 14px; line-height: 1.48; }
# .cs-label { font-weight: 700; color: var(--muted); margin-right: 4px; }

# .cs-quote {
#   margin-top: 12px;
#   padding: 12px 16px;
#   background: linear-gradient(180deg, rgba(255, 255, 255, 0.72) 0%, rgba(245, 206, 199, 0.56) 100%);
#   border: 1px solid rgba(255, 255, 255, 0.85);
#   border-left: 4px solid var(--rose);
#   border-radius: 0 12px 12px 0;
#   font-size: 14px;
#   color: var(--ink);
# }

# .cs-link { color: #843130; font-weight: 600; text-decoration: underline; word-break: break-all; }

# .cs-notice, .cs-grounded {
#   background: var(--aero-glass-card);
#   backdrop-filter: blur(16px) saturate(145%);
#   -webkit-backdrop-filter: blur(16px) saturate(145%);
#   border: 1.5px solid var(--aero-border);
#   outline: 1px solid var(--aero-outline);
#   border-radius: 20px;
#   padding: 18px 22px;
#   color: var(--ink);
#   font-size: 14.5px;
#   box-shadow: var(--aero-shadow);
# }

# .cs-grounded h3 { font-family: 'Newsreader', Georgia, serif; font-size: 20px; margin: 0 0 10px; }
# .cs-grounded ol { padding-left: 20px; margin: 8px 0 14px; }
# .cs-grounded li { margin-bottom: 8px; line-height: 1.48; }

# .cs-footer {
#   margin-top: 16px;
#   padding: 12px 18px;
#   background: linear-gradient(180deg, rgba(255, 255, 255, 0.72) 0%, rgba(255, 245, 238, 0.52) 100%);
#   backdrop-filter: blur(10px);
#   border: 1.5px solid rgba(255, 255, 255, 0.88);
#   border-radius: 999px;
#   color: var(--muted);
#   font-size: 13px;
#   text-align: center;
# }

# @media (max-width: 640px) {
#   .cs-header { flex-direction: column; align-items: flex-start; gap: 12px; padding: 18px; }
# }
# """

# HEAD_STYLE = f"<style>{AERO_CSS}</style>"

# DISCLAIMER_HTML = (
#     '<div class="cs-footer">'
#     "This tool helps you check; it is not a final judgement. "
#     "Journals missing from the databases appear as 'check manually'."
#     "</div>"
# )


# def _esc(val):
#     return html.escape(str(val or ""))


# def _verdict_badge(verdict):
#     meta = VERDICT_META.get(
#         verdict, {"icon": "•", "label": verdict or "Unknown", "cls": "verdict-warn"}
#     )
#     return (
#         f'<span class="cs-badge {meta["cls"]}">'
#         f'{_esc(meta["icon"])} {_esc(meta["label"])}</span>'
#     )


# def _render_notice(message, is_error=False):
#     border = "border-left: 6px solid var(--fake-fg);" if is_error else ""
#     return f'<div class="cs-notice" style="{border}">{_esc(message)}</div>'


# def render(results):
#     if not results:
#         return _render_notice(
#             "No citations were found in that text. Paste an answer that includes its references."
#         )

#     counts = {}
#     for r in results:
#         v = r["verdict"]
#         counts[v] = counts.get(v, 0) + 1

#     badges_html = "".join(
#         f'<span class="cs-badge {VERDICT_META.get(k, {"cls": "verdict-warn"})["cls"]}">'
#         f'{_esc(VERDICT_META.get(k, {"icon": "•"})["icon"])} {v} {_esc(k)}</span>'
#         for k, v in counts.items()
#     )

#     parts = [
#         '<div class="cs-summary">',
#         f'<div class="cs-summary-total">{len(results)} citation(s) checked</div>',
#         f'<div class="cs-badges">{badges_html}</div>',
#         "</div>",
#     ]

#     for i, r in enumerate(results, 1):
#         rows = []
#         if r.get("problems"):
#             rows.append(
#                 f'<div class="cs-row"><span class="cs-label">Why:</span> '
#                 f'{_esc("; ".join(r["problems"]))}</div>'
#             )

#         rec = r.get("rec")
#         if rec:
#             rows.append(
#                 f'<div class="cs-row"><span class="cs-label">Official record ({_esc(rec["source"])}):</span> '
#                 f'{_esc(rec["title"])} ({_esc(rec["year"])}, {_esc(rec["journal"])})</div>'
#             )

#         if r.get("fix"):
#             doi = _esc(r["fix"])
#             link = f"https://doi.org/{doi}"
#             if r.get("doi_rec"):
#                 rows.append(
#                     f'<div class="cs-row"><span class="cs-label">The DOI you gave opens:</span> '
#                     f'{_esc(r["doi_rec"]["title"])}</div>'
#                 )
#                 rows.append(
#                     f'<div class="cs-row"><span class="cs-label">A paper with your title exists, DOI:</span> '
#                     f'<a class="cs-link" href="{link}" target="_blank" rel="noopener">{doi}</a></div>'
#                 )
#             else:
#                 rows.append(
#                     f'<div class="cs-row"><span class="cs-label">Corrected DOI:</span> '
#                     f'<a class="cs-link" href="{link}" target="_blank" rel="noopener">{doi}</a></div>'
#                 )

#         if r["label"] != "cannot_tell" or r.get("note"):
#             rel_text = RELEVANCE.get(r["label"], r["label"])
#             reason = f". {r['reason']}" if r.get("reason") else ""
#             rows.append(
#                 f'<div class="cs-row"><span class="cs-label">Does it answer your question?</span> '
#                 f'{_esc(rel_text + reason)}</div>'
#             )
#         else:
#             rows.append(
#                 '<div class="cs-row"><span class="cs-label">Does it answer your question?</span> '
#                 "Not checked (no abstract available)</div>"
#             )

#         if r.get("note"):
#             rows.append(f'<div class="cs-row">{_esc(r["note"])}</div>')

#         quote_html = ""
#         if r.get("explanation"):
#             quote_html = f'<div class="cs-quote">{_esc(r["explanation"])}</div>'

#         parts.append(
#             '<article class="cs-card">'
#             '<div class="cs-card-top">'
#             f'<span class="cs-index">Reference #{i}</span>'
#             f'{_verdict_badge(r["verdict"])}'
#             "</div>"
#             f'<h3 class="cs-card-title">{_esc(r["title"])}</h3>'
#             f'<div class="cs-rows">{"".join(rows)}</div>'
#             f"{quote_html}"
#             "</article>"
#         )

#     parts.append(DISCLAIMER_HTML)
#     return "\n".join(parts)


# def check(question, answer):
#     if not (answer or "").strip():
#         return _render_notice("Paste a chatbot answer that includes references.")
#     try:
#         return render(verifier.verify_answer((question or "").strip(), answer))
#     except llm.LLMError as e:
#         return _render_notice(f"⚠️ {e}", is_error=True)
#     except requests.RequestException:
#         return _render_notice(
#             "⚠️ Could not reach the scholarly databases. Please try again in a minute.",
#             is_error=True,
#         )


# def fix(question):
#     if not (question or "").strip():
#         return _render_notice("Type a question first.")
#     try:
#         g = verifier.grounded_answer(question.strip())
#     except llm.LLMError as e:
#         return _render_notice(f"⚠️ {e}", is_error=True)
#     except requests.RequestException:
#         return _render_notice(
#             "⚠️ Could not reach the scholarly databases. Please try again in a minute.",
#             is_error=True,
#         )

#     parts = [
#         '<div class="cs-grounded">',
#         "<h3>Answer using only papers retrieved from the database</h3>",
#         f"<p>{_esc(g['answer']).replace(chr(10), '<br>')}</p>",
#     ]
#     if g.get("sources"):
#         parts.append("<h3>Sources</h3><ol>")
#         for s in g["sources"]:
#             link = html.escape(str(s["link"]), quote=True)
#             parts.append(
#                 f"<li><strong>{_esc(s['title'])}</strong> "
#                 f"({_esc(s['year'])}, {_esc(s['journal'])}) — "
#                 f'<a class="cs-link" href="{link}" target="_blank" rel="noopener">DOI link</a></li>'
#             )
#         parts.append("</ol>")
#         parts.append(
#             '<div class="cs-quote">Every source above is a real record from the database, '
#             "so the chatbot cannot cite a paper that does not exist. "
#             "Check that each source truly supports the sentence it is attached to.</div>"
#         )
#     parts.append("</div>")
#     parts.append(DISCLAIMER_HTML)
#     return "\n".join(parts)


# with gr.Blocks(title="CiteSure AI", theme=gr.themes.Base(), head=HEAD_STYLE) as demo:
#     gr.HTML(
#         '<header class="cs-header">'
#         f'<div class="cs-logo-wrap">{LOGO_SVG}</div>'
#         '<div class="cs-header-copy">'
#         '<h1 class="cs-title">CiteSure AI</h1>'
#         '<p class="cs-sub">'
#         "Paste a chatbot's answer with its references. The databases (Crossref, OpenAlex) decide whether each "
#         "paper exists; the LLM only reads abstracts and explains."
#         "</p>"
#         "</div>"
#         "</header>"
#     )

#     with gr.Tabs():
#         with gr.Tab("Check a chatbot answer"):
#             with gr.Column(elem_classes=["cs-form-panel"]):
#                 q = gr.Textbox(
#                     label="Your question",
#                     placeholder="What did you ask the chatbot?",
#                 )
#                 a = gr.Textbox(
#                     label="Chatbot answer (with its references)",
#                     lines=8,
#                     placeholder="Paste the chatbot's answer and numbered/DOI references here...",
#                 )
#                 btn = gr.Button("Check citations", variant="primary")
#             gr.Examples(
#                 examples=[[EXAMPLE_Q1, EXAMPLE_A1], [EXAMPLE_Q2, EXAMPLE_A2]],
#                 inputs=[q, a],
#                 label="Try an example",
#             )
#             out = gr.HTML(
#                 value=_render_notice(
#                     "Run a check (or click an example) to see the summary and per-reference cards."
#                 )
#             )
#             btn.click(
#                 fn=lambda: _render_notice("Checking citations against Crossref & OpenAlex…"),
#                 outputs=out,
#             ).then(check, [q, a], out)

#         with gr.Tab("Answer from real papers"):
#             with gr.Column(elem_classes=["cs-form-panel"]):
#                 q2 = gr.Textbox(
#                     label="Your question",
#                     placeholder="e.g. effect of UPI on street vendor income in India",
#                 )
#                 btn2 = gr.Button("Answer using retrieved papers only", variant="primary")
#             out2 = gr.HTML(
#                 value=_render_notice(
#                     "Ask a question to generate an answer grounded in retrieved database records."
#                 )
#             )
#             btn2.click(
#                 fn=lambda: _render_notice("Retrieving papers and drafting a grounded answer…"),
#                 outputs=out2,
#             ).then(fix, q2, out2)

# if __name__ == "__main__":
#     demo.launch()
