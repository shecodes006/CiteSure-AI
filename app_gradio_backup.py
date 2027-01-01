# """app.py - web interface (Gradio) for the citation verifier.

# Run:   python app.py      then open the link it prints (inside Google Colab it appears below the cell).
# Needs: GROQ_API_KEY (or GEMINI_API_KEY with LLM_PROVIDER=gemini). See README.md.
# Nothing a user types is saved or logged.
# """
# import gradio as gr
# import requests

# import llm
# import verifier

# EMOJI = {"Verified": "✅", "Needs human check": "⚠️", "Likely fabricated": "❌", "Error": "⚠️"}
# RELEVANCE = {
#     "supports": "supports what you asked about",
#     "partly": "only partly answers what you asked about",
#     "does_not_address": "does not appear to answer what you asked about",
#     "cannot_tell": "relevance not checked (no abstract available)",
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


# def render(results):
#     if not results:
#         return "No citations were found in that text. Paste an answer that includes its references."
#     counts = {}
#     for r in results:
#         counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1
#     head = " · ".join(f"{EMOJI.get(k, '')} {v} {k}" for k, v in counts.items())
#     lines = [f"**{len(results)} citation(s) checked:** {head}", ""]
#     for i, r in enumerate(results, 1):
#         lines.append(f"### {i}. {EMOJI.get(r['verdict'], '')} {r['verdict']}")
#         lines.append(f"**Chatbot cited:** {r['title']}")
#         if r["problems"]:
#             lines.append(f"- **Why:** {'; '.join(r['problems'])}")
#         rec = r.get("rec")
#         if rec:
#             lines.append(f"- **Official record ({rec['source']}):** {rec['title']} ({rec['year']}, {rec['journal']})")
#         if r.get("fix"):
#             link = "https://doi.org/" + r["fix"]
#             if r.get("doi_rec"):
#                 lines.append(f"- **The DOI you gave opens:** {r['doi_rec']['title']}")
#                 lines.append(f"- **A paper with your title exists, DOI:** [{r['fix']}]({link})")
#             else:
#                 lines.append(f"- **Corrected DOI:** [{r['fix']}]({link})")
#         if r["label"] != "cannot_tell" or r.get("note"):
#             lines.append(f"- **Does it answer your question?** {RELEVANCE[r['label']]}"
#                          + (f". {r['reason']}" if r["reason"] else ""))
#         if r.get("note"):
#             lines.append(f"- {r['note']}")
#         if r["explanation"]:
#             lines.append(f"\n> {r['explanation']}")
#         lines.append("")
#     lines.append("*This tool helps you check; it is not a final judgement. "
#                  "Journals missing from the databases appear as 'check manually'.*")
#     return "\n".join(lines)


# def check(question, answer):
#     if not (answer or "").strip():
#         return "Paste a chatbot answer that includes references."
#     try:
#         return render(verifier.verify_answer((question or "").strip(), answer))
#     except llm.LLMError as e:
#         return f"⚠️ {e}"
#     except requests.RequestException:
#         return "⚠️ Could not reach the scholarly databases. Please try again in a minute."


# def fix(question):
#     if not (question or "").strip():
#         return "Type a question first."
#     try:
#         g = verifier.grounded_answer(question.strip())
#     except llm.LLMError as e:
#         return f"⚠️ {e}"
#     except requests.RequestException:
#         return "⚠️ Could not reach the scholarly databases. Please try again in a minute."
#     md = ["### Answer using only papers retrieved from the database", g["answer"], ""]
#     if g["sources"]:
#         md.append("### Sources")
#         for s in g["sources"]:
#             md.append(f"{s['n']}. {s['title']} ({s['year']}, {s['journal']}) - [DOI]({s['link']})")
#         md.append("\n*Every source above is a real record from the database, so the chatbot cannot cite a paper that does not exist. "
#                   "Check that each source truly supports the sentence it is attached to.*")
#     return "\n".join(md)


# with gr.Blocks(title="Break the Machine: AI citation verifier") as demo:
#     gr.Markdown("# Break the Machine: AI citation verifier\n"
#                 "Paste a chatbot's answer with its references. The databases (Crossref, OpenAlex) decide whether each "
#                 "paper exists; the LLM only reads abstracts and explains. Nothing you type is stored.")
#     with gr.Tab("Check a chatbot answer"):
#         q = gr.Textbox(label="Your question", placeholder="What did you ask the chatbot?")
#         a = gr.Textbox(label="Chatbot answer (with its references)", lines=10)
#         btn = gr.Button("Check citations", variant="primary")
#         out = gr.Markdown()
#         btn.click(check, [q, a], out)
#         gr.Examples(examples=[[EXAMPLE_Q1, EXAMPLE_A1], [EXAMPLE_Q2, EXAMPLE_A2]], inputs=[q, a])
#     with gr.Tab("Fix: answer from real papers"):
#         q2 = gr.Textbox(label="Your question", placeholder="e.g. effect of UPI on street vendor income in India")
#         btn2 = gr.Button("Answer using retrieved papers only", variant="primary")
#         out2 = gr.Markdown()
#         btn2.click(fix, q2, out2)

# if __name__ == "__main__":
#     demo.launch()
#----------------------------------------------------------------
# """app.py - web interface (Gradio) for CiteSure AI.

# Run:   python app.py      then open the link it prints (inside Google Colab it appears below the cell).
# Needs: GROQ_API_KEY (or GEMINI_API_KEY with LLM_PROVIDER=gemini). See README.md.
# Nothing a user types is saved or logged.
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

# PAPER_CSS = """
# @import url('https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,600;0,6..72,700;1,6..72,400&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

# :root {
#   --paper-bg: #F4EFE6;
#   --paper-card: #FAF7F2;
#   --paper-ink: #1C1917;
#   --paper-muted: #57534E;
#   --paper-border: #D6CEC0;
#   --accent-rust: #C84B11;
#   --accent-rust-hover: #A83D0C;
#   --ok-bg: #EAF4EE;
#   --ok-fg: #1B5E3A;
#   --ok-bd: #9BC9AE;
#   --warn-bg: #FDF5E6;
#   --warn-fg: #8A4B08;
#   --warn-bd: #E5BE75;
#   --fake-bg: #FBECE9;
#   --fake-fg: #991B1B;
#   --fake-bd: #E3A59B;
# }

# .gradio-container {
#   background: var(--paper-bg) !important;
#   color: var(--paper-ink) !important;
#   font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
#   max-width: 1080px !important;
#   margin: 0 auto !important;
# }

# .cs-masthead {
#   background: var(--paper-card);
#   border: 1px solid var(--paper-border);
#   border-top: 3px solid var(--accent-rust);
#   border-radius: 6px;
#   padding: 20px 24px 18px;
#   margin-bottom: 14px;
# }

# .cs-kicker-row {
#   display: flex;
#   flex-wrap: wrap;
#   justify-content: space-between;
#   align-items: center;
#   gap: 8px;
#   font-size: 11px;
#   letter-spacing: 0.12em;
#   text-transform: uppercase;
#   color: var(--paper-muted);
#   margin-bottom: 8px;
#   font-weight: 600;
# }

# .cs-privacy-pill {
#   background: var(--paper-bg);
#   border: 1px solid var(--paper-border);
#   color: var(--paper-ink);
#   padding: 3px 10px;
#   border-radius: 999px;
#   font-size: 11px;
#   letter-spacing: 0.02em;
#   text-transform: none;
#   font-weight: 600;
# }

# .cs-title {
#   font-family: 'Newsreader', Georgia, serif !important;
#   font-size: clamp(30px, 4vw, 42px) !important;
#   line-height: 1.08 !important;
#   font-weight: 700 !important;
#   color: var(--paper-ink) !important;
#   margin: 0 0 6px !important;
# }

# .cs-title em {
#   color: var(--accent-rust);
#   font-style: italic;
# }

# .cs-subtitle {
#   margin: 0;
#   color: var(--paper-muted);
#   font-size: 15px;
#   line-height: 1.45;
# }

# /* Tabs */
# .gradio-container .tab-nav {
#   border-bottom: 1px solid var(--paper-border) !important;
#   gap: 6px !important;
# }

# .gradio-container .tab-nav button {
#   font-family: 'Plus Jakarta Sans', sans-serif !important;
#   font-weight: 600 !important;
#   color: var(--paper-muted) !important;
#   background: transparent !important;
#   border: 1px solid transparent !important;
#   border-bottom: none !important;
#   border-radius: 6px 6px 0 0 !important;
#   padding: 10px 16px !important;
# }

# .gradio-container .tab-nav button.selected {
#   color: var(--paper-ink) !important;
#   background: var(--paper-card) !important;
#   border-color: var(--paper-border) !important;
#   border-bottom: 2px solid var(--accent-rust) !important;
# }

# /* Inputs & Primary CTA */
# .gradio-container textarea,
# .gradio-container input[type="text"] {
#   background: var(--paper-card) !important;
#   color: var(--paper-ink) !important;
#   border: 1px solid var(--paper-border) !important;
#   border-radius: 6px !important;
# }

# .gradio-container button.primary {
#   background: var(--accent-rust) !important;
#   color: #FFFFFF !important;
#   border: none !important;
#   border-radius: 6px !important;
#   font-weight: 600 !important;
#   padding: 11px 18px !important;
# }

# .gradio-container button.primary:hover {
#   background: var(--accent-rust-hover) !important;
# }

# /* Summary Strip */
# .cs-summary {
#   background: var(--paper-card);
#   border: 1px solid var(--paper-border);
#   border-left: 4px solid var(--paper-ink);
#   border-radius: 6px;
#   padding: 14px 18px;
#   margin-bottom: 14px;
#   display: flex;
#   flex-wrap: wrap;
#   align-items: center;
#   justify-content: space-between;
#   gap: 10px;
# }

# .cs-summary-total {
#   font-family: 'Newsreader', Georgia, serif;
#   font-size: 20px;
#   font-weight: 700;
#   color: var(--paper-ink);
# }

# .cs-badges {
#   display: flex;
#   flex-wrap: wrap;
#   gap: 8px;
# }

# .cs-badge {
#   display: inline-flex;
#   align-items: center;
#   gap: 6px;
#   padding: 4px 11px;
#   border-radius: 999px;
#   font-size: 13px;
#   font-weight: 600;
#   border: 1px solid transparent;
# }

# /* Result Cards */
# .cs-card {
#   background: var(--paper-card);
#   border: 1px solid var(--paper-border);
#   border-radius: 6px;
#   padding: 16px 18px;
#   margin-bottom: 12px;
# }

# .cs-card-top {
#   display: flex;
#   flex-wrap: wrap;
#   align-items: center;
#   justify-content: space-between;
#   gap: 8px;
#   margin-bottom: 10px;
#   padding-bottom: 8px;
#   border-bottom: 1px dashed var(--paper-border);
# }

# .cs-index {
#   font-size: 12px;
#   font-weight: 700;
#   letter-spacing: 0.08em;
#   text-transform: uppercase;
#   color: var(--paper-muted);
# }

# .verdict-verified {
#   background: var(--ok-bg);
#   color: var(--ok-fg);
#   border-color: var(--ok-bd);
# }

# .verdict-warn {
#   background: var(--warn-bg);
#   color: var(--warn-fg);
#   border-color: var(--warn-bd);
# }

# .verdict-fake {
#   background: var(--fake-bg);
#   color: var(--fake-fg);
#   border-color: var(--fake-bd);
# }

# .cs-card-title {
#   font-family: 'Newsreader', Georgia, serif;
#   font-size: 19px;
#   font-weight: 600;
#   line-height: 1.3;
#   color: var(--paper-ink);
#   margin: 0 0 10px;
# }

# .cs-rows {
#   display: grid;
#   gap: 6px;
#   font-size: 14px;
#   line-height: 1.48;
# }

# .cs-row {
#   color: var(--paper-ink);
# }

# .cs-label {
#   font-weight: 700;
#   color: var(--paper-muted);
#   margin-right: 4px;
# }

# .cs-quote {
#   margin-top: 12px;
#   padding: 10px 14px;
#   background: var(--paper-bg);
#   border-left: 3px solid var(--accent-rust);
#   border-radius: 0 4px 4px 0;
#   font-size: 14px;
#   color: var(--paper-ink);
# }

# .cs-link {
#   color: var(--accent-rust);
#   font-weight: 600;
#   text-decoration: underline;
#   word-break: break-all;
# }

# .cs-notice {
#   background: var(--paper-card);
#   border: 1px solid var(--paper-border);
#   border-radius: 6px;
#   padding: 16px 18px;
#   color: var(--paper-muted);
#   font-size: 14px;
# }

# .cs-grounded {
#   background: var(--paper-card);
#   border: 1px solid var(--paper-border);
#   border-radius: 6px;
#   padding: 18px 20px;
# }

# .cs-grounded h3 {
#   font-family: 'Newsreader', Georgia, serif;
#   font-size: 20px;
#   margin: 0 0 10px;
#   color: var(--paper-ink);
# }

# .cs-grounded ol {
#   padding-left: 20px;
#   margin: 8px 0 14px;
# }

# .cs-grounded li {
#   margin-bottom: 8px;
#   line-height: 1.48;
# }

# .cs-footer {
#   margin-top: 14px;
#   padding: 12px 16px;
#   border-top: 1px solid var(--paper-border);
#   color: var(--paper-muted);
#   font-size: 13px;
#   text-align: center;
# }
# """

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
#     border = "border-left: 4px solid var(--fake-fg); color: var(--paper-ink);" if is_error else ""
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
#                 'Not checked (no abstract available)</div>'
#             )

#         if r.get("note"):
#             rows.append(f'<div class="cs-row">{_esc(r["note"])}</div>')

#         quote_html = ""
#         if r.get("explanation"):
#             quote_html = f'<div class="cs-quote">{_esc(r["explanation"])}</div>'

#         card = (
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
#         parts.append(card)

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


# with gr.Blocks(title="CiteSure AI") as demo:
#     gr.HTML(
#         '<header class="cs-masthead">'
#         '<div class="cs-kicker-row">'
#         "<span>Crossref · OpenAlex · Citation Audit</span>"
#         '<span class="cs-privacy-pill">Nothing you type is stored.</span>'
#         "</div>"
#         '<h1 class="cs-title">CiteSure <em>AI</em></h1>'
#         '<p class="cs-subtitle">'
#         "Check whether a chatbot's research references actually exist and match your question."
#         "</p>"
#         "</header>"
#     )

#     with gr.Tabs():
#         with gr.Tab("Check a chatbot answer"):
#             with gr.Row():
#                 with gr.Column(scale=5):
#                     q = gr.Textbox(
#                         label="Your question",
#                         placeholder="What did you ask the chatbot?",
#                     )
#                     a = gr.Textbox(
#                         label="Chatbot answer (with its references)",
#                         lines=10,
#                         placeholder="Paste the chatbot's answer and numbered/DOI references here...",
#                     )
#                     btn = gr.Button("Check citations", variant="primary")
#                     gr.Examples(
#                         examples=[[EXAMPLE_Q1, EXAMPLE_A1], [EXAMPLE_Q2, EXAMPLE_A2]],
#                         inputs=[q, a],
#                         label="Try an example",
#                     )
#                 with gr.Column(scale=7):
#                     out = gr.HTML(
#                         value=_render_notice(
#                             "Run a check (or click an example) to see the summary and per-reference cards."
#                         )
#                     )

#             btn.click(
#                 fn=lambda: _render_notice("Checking citations against Crossref & OpenAlex…"),
#                 outputs=out,
#             ).then(check, [q, a], out)

#         with gr.Tab("Answer from real papers"):
#             with gr.Row():
#                 with gr.Column(scale=5):
#                     q2 = gr.Textbox(
#                         label="Your question",
#                         placeholder="e.g. effect of UPI on street vendor income in India",
#                     )
#                     btn2 = gr.Button("Answer using retrieved papers only", variant="primary")
#                 with gr.Column(scale=7):
#                     out2 = gr.HTML(
#                         value=_render_notice(
#                             "Ask a question to generate an answer grounded in retrieved database records."
#                         )
#                     )

#             btn2.click(
#                 fn=lambda: _render_notice("Retrieving papers and drafting a grounded answer…"),
#                 outputs=out2,
#             ).then(fix, q2, out2)

# if __name__ == "__main__":
#     demo.launch(css=PAPER_CSS)

#------22222222divya
# """app.py - web interface (Gradio) for the citation verifier.

# Run:   python app.py      then open the link it prints (inside Google Colab it appears below the cell).
# Needs: GROQ_API_KEY (or GEMINI_API_KEY with LLM_PROVIDER=gemini). See README.md.
# Nothing a user types is saved or logged.
# """
# import gradio as gr
# import requests
# from builtins import enumerate

# import llm
# import verifier

# EMOJI = {"Verified": "✅", "Needs human check": "⚠️", "Likely fabricated": "❌", "Error": "⚠️"}
# RELEVANCE = {
#     "supports": "supports what you asked about",
#     "partly": "only partly answers what you asked about",
#     "does_not_address": "does not appear to answer what you asked about",
#     "cannot_tell": "relevance not checked (no abstract available)",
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

# VINTAGE_TEAL_BROWN_CSS = """
# @import url('https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,600;6..72,700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

# :root {
#   --bg-parchment: #EFE4CE;
#   --bg-parchment-deep: #E5D6B8;
#   --surface-card: #FAF4E8;
#   --surface-teal: #0F4C5C;
#   --surface-teal-dark: #0A3844;
#   --accent-brown: #6E3B1E;
#   --accent-brown-hover: #562D16;
#   --ink-primary: #1F1915;
#   --ink-muted: #5C4E42;
#   --ink-on-dark: #F7F1E5;
#   --border-brown: #C9B293;
#   --border-teal: #0F4C5C;
#   --ok-bg: #EAF4EE;
#   --ok-border: #1F6E4A;
#   --ok-text: #145336;
#   --warn-bg: #FDF4E2;
#   --warn-border: #A86416;
#   --warn-text: #7A460B;
#   --bad-bg: #FBEAE6;
#   --bad-border: #9E2A2B;
#   --bad-text: #731B1C;
# }

# .gradio-container {
#   background:
#     radial-gradient(circle at top left, rgba(255, 250, 240, 0.72), transparent 45%),
#     radial-gradient(circle at bottom right, rgba(110, 59, 30, 0.08), transparent 50%),
#     repeating-linear-gradient(
#       90deg,
#       rgba(110, 59, 30, 0.018) 0px,
#       rgba(110, 59, 30, 0.018) 1px,
#       transparent 1px,
#       transparent 28px
#     ),
#     var(--bg-parchment) !important;
#   color: var(--ink-primary) !important;
#   font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif !important;
#   max-width: 1120px !important;
# }

# #cc-header {
#   background: var(--surface-card) !important;
#   border: 1.5px solid var(--border-brown) !important;
#   border-top: 4px solid var(--surface-teal) !important;
#   border-radius: 14px !important;
#   padding: 18px 22px !important;
#   box-shadow: 0 6px 18px rgba(31, 25, 21, 0.07) !important;
# }

# #cc-header h1 {
#   font-family: 'Newsreader', Georgia, serif !important;
#   color: var(--surface-teal) !important;
#   font-size: 1.9rem !important;
#   letter-spacing: -0.01em;
#   margin: 0 0 6px 0 !important;
# }

# #cc-header .cc-sub {
#   color: var(--ink-muted) !important;
#   margin: 0 !important;
#   font-size: 0.96rem !important;
# }

# #cc-header .cc-privacy {
#   display: inline-block;
#   margin-top: 10px;
#   padding: 4px 12px;
#   border-radius: 999px;
#   background: var(--bg-parchment-deep);
#   border: 1px solid var(--border-brown);
#   color: var(--accent-brown);
#   font-size: 0.82rem;
#   font-weight: 600;
# }

# .tabs > .tab-nav {
#   background: var(--surface-card) !important;
#   border: 1.5px solid var(--border-brown) !important;
#   border-radius: 12px !important;
#   padding: 5px !important;
#   gap: 6px !important;
# }

# .tabs > .tab-nav > button {
#   border-radius: 9px !important;
#   border: none !important;
#   color: var(--ink-muted) !important;
#   font-weight: 600 !important;
#   background: transparent !important;
# }

# .tabs > .tab-nav > button.selected {
#   background: var(--surface-teal) !important;
#   color: var(--ink-on-dark) !important;
#   box-shadow: 0 2px 8px rgba(15, 76, 92, 0.25) !important;
# }

# #cc-input-panel {
#   background: var(--surface-teal) !important;
#   border: 1.5px solid var(--surface-teal-dark) !important;
#   border-radius: 14px !important;
#   padding: 18px !important;
#   box-shadow: 0 8px 20px rgba(15, 76, 92, 0.16) !important;
# }

# #cc-input-panel label,
# #cc-input-panel span {
#   color: var(--ink-on-dark) !important;
#   font-weight: 600 !important;
# }

# #cc-input-panel textarea,
# #cc-input-panel input {
#   background: var(--surface-card) !important;
#   color: var(--ink-primary) !important;
#   border: 1.5px solid var(--border-brown) !important;
#   border-radius: 10px !important;
# }

# button.primary,
# button[variant="primary"] {
#   background: var(--accent-brown) !important;
#   color: var(--ink-on-dark) !important;
#   border: 1.5px solid var(--accent-brown-hover) !important;
#   border-radius: 10px !important;
#   font-weight: 700 !important;
#   letter-spacing: 0.01em;
#   box-shadow: 0 4px 12px rgba(110, 59, 30, 0.28) !important;
# }

# button.primary:hover,
# button[variant="primary"]:hover {
#   background: var(--accent-brown-hover) !important;
# }

# #cc-output,
# #cc-output-2 {
#   background: var(--surface-card) !important;
#   border: 1.5px solid var(--border-brown) !important;
#   border-radius: 14px !important;
#   padding: 18px 22px !important;
#   color: var(--ink-primary) !important;
#   box-shadow: 0 4px 14px rgba(31, 25, 21, 0.06) !important;
# }

# #cc-output h3,
# #cc-output-2 h3 {
#   font-family: 'Newsreader', Georgia, serif !important;
#   color: var(--surface-teal) !important;
#   border-bottom: 1px solid var(--border-brown);
#   padding-bottom: 6px;
#   margin-top: 18px !important;
# }

# #cc-output blockquote,
# #cc-output-2 blockquote {
#   background: var(--bg-parchment-deep) !important;
#   border-left: 4px solid var(--accent-brown) !important;
#   color: var(--ink-primary) !important;
#   border-radius: 0 8px 8px 0;
#   padding: 10px 14px !important;
#   margin: 10px 0 !important;
# }

# #cc-output a,
# #cc-output-2 a {
#   color: var(--accent-brown) !important;
#   font-weight: 600;
#   text-decoration: underline;
# }

# .gradio-container .examples {
#   background: var(--surface-card) !important;
#   border: 1.5px solid var(--border-brown) !important;
#   border-radius: 12px !important;
#   padding: 10px !important;
# }
# """

# VINTAGE_TEAL_BROWN_THEME = gr.themes.Soft(
#     primary_hue=gr.themes.colors.amber,
#     secondary_hue=gr.themes.colors.teal,
#     neutral_hue=gr.themes.colors.stone,
#     font=[gr.themes.GoogleFont("Plus Jakarta Sans"), "system-ui", "sans-serif"],
#     font_mono=[gr.themes.GoogleFont("JetBrains Mono"), "monospace"],
# ).set(
#     body_background_fill="#EFE4CE",
#     body_background_fill_dark="#EFE4CE",
#     body_text_color="#1F1915",
#     body_text_color_dark="#1F1915",
#     block_background_fill="#FAF4E8",
#     block_background_fill_dark="#FAF4E8",
#     block_border_color="#C9B293",
#     block_border_color_dark="#C9B293",
#     input_background_fill="#FAF4E8",
#     input_background_fill_dark="#FAF4E8",
#     button_primary_background_fill="#6E3B1E",
#     button_primary_background_fill_hover="#562D16",
#     button_primary_text_color="#F7F1E5",
# )


# def render(results):
#     if not results:
#         return "No citations were found in that text. Paste an answer that includes its references."
#     counts = {}
#     for r in results:
#         counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1
#     head = " · ".join(f"{EMOJI.get(k, '')} {v} {k}" for k, v in counts.items())
#     lines = [f"**{len(results)} citation(s) checked:** {head}", ""]
#     for i, r in enumerate(results, 1):
#         lines.append(f"### {i}. {EMOJI.get(r['verdict'], '')} {r['verdict']}")
#         lines.append(f"**Chatbot cited:** {r['title']}")
#         if r["problems"]:
#             lines.append(f"- **Why:** {'; '.join(r['problems'])}")
#         rec = r.get("rec")
#         if rec:
#             lines.append(f"- **Official record ({rec['source']}):** {rec['title']} ({rec['year']}, {rec['journal']})")
#         if r.get("fix"):
#             link = "https://doi.org/" + r["fix"]
#             if r.get("doi_rec"):
#                 lines.append(f"- **The DOI you gave opens:** {r['doi_rec']['title']}")
#                 lines.append(f"- **A paper with your title exists, DOI:** [{r['fix']}]({link})")
#             else:
#                 lines.append(f"- **Corrected DOI:** [{r['fix']}]({link})")
#         if r["label"] != "cannot_tell" or r.get("note"):
#             lines.append(f"- **Does it answer your question?** {RELEVANCE[r['label']]}"
#                          + (f". {r['reason']}" if r["reason"] else ""))
#         if r.get("note"):
#             lines.append(f"- {r['note']}")
#         if r["explanation"]:
#             lines.append(f"\n> {r['explanation']}")
#         lines.append("")
#     lines.append("*This tool helps you check; it is not a final judgement. "
#                  "Journals missing from the databases appear as 'check manually'.*")
#     return "\n".join(lines)


# def check(question, answer):
#     if not (answer or "").strip():
#         return "Paste a chatbot answer that includes references."
#     try:
#         return render(verifier.verify_answer((question or "").strip(), answer))
#     except llm.LLMError as e:
#         return f"⚠️ {e}"
#     except requests.RequestException:
#         return "⚠️ Could not reach the scholarly databases. Please try again in a minute."


# def fix(question):
#     if not (question or "").strip():
#         return "Type a question first."
#     try:
#         g = verifier.grounded_answer(question.strip())
#     except llm.LLMError as e:
#         return f"⚠️ {e}"
#     except requests.RequestException:
#         return "⚠️ Could not reach the scholarly databases. Please try again in a minute."
#     md = ["### Answer using only papers retrieved from the database", g["answer"], ""]
#     if g["sources"]:
#         md.append("### Sources")
#         for s in g["sources"]:
#             md.append(f"{s['n']}. {s['title']} ({s['year']}, {s['journal']}) - [DOI]({s['link']})")
#         md.append("\n*Every source above is a real record from the database, so the chatbot cannot cite a paper that does not exist. "
#                   "Check that each source truly supports the sentence it is attached to.*")
#     return "\n".join(md)


# with gr.Blocks(
#     title="Break the Machine: AI citation verifier",
#     theme=VINTAGE_TEAL_BROWN_THEME,
#     css=VINTAGE_TEAL_BROWN_CSS,
# ) as demo:
#     gr.HTML(
#         "<div id='cc-header'>"
#         "<h1>Break the Machine: AI citation verifier</h1>"
#         "<p class='cc-sub'>Paste a chatbot's answer with its references. The databases (Crossref, OpenAlex) decide "
#         "whether each paper exists; the LLM only reads abstracts and explains.</p>"
#         "<span class='cc-privacy'>Nothing you type is stored.</span>"
#         "</div>"
#     )
#     with gr.Tabs():
#         with gr.Tab("Check a chatbot answer"):
#             with gr.Column(elem_id="cc-input-panel"):
#                 q = gr.Textbox(label="Your question", placeholder="What did you ask the chatbot?")
#                 a = gr.Textbox(label="Chatbot answer (with its references)", lines=10)
#                 btn = gr.Button("Check citations", variant="primary")
#             out = gr.Markdown(elem_id="cc-output")
#             btn.click(check, [q, a], out)
#             gr.Examples(examples=[[EXAMPLE_Q1, EXAMPLE_A1], [EXAMPLE_Q2, EXAMPLE_A2]], inputs=[q, a])
#         with gr.Tab("Fix: answer from real papers"):
#             with gr.Column(elem_id="cc-input-panel"):
#                 q2 = gr.Textbox(label="Your question", placeholder="e.g. effect of UPI on street vendor income in India")
#                 btn2 = gr.Button("Answer using retrieved papers only", variant="primary")
#             out2 = gr.Markdown(elem_id="cc-output-2")
#             btn2.click(fix, q2, out2)

# if __name__ == "__main__":
#     demo.launch()

#-------------33me 
# """app.py - web interface (Gradio) for CiteSure AI.

# Run:   python app.py      then open the link it prints (inside Google Colab it appears below the cell).
# Needs: GROQ_API_KEY (or GEMINI_API_KEY with LLM_PROVIDER=gemini). See README.md.
# Nothing a user types is saved or logged.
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

# PAPER_CSS = """
# @import url('https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,600;0,6..72,700;1,6..72,400&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

# :root, .dark, body, body.dark, .gradio-container, .gradio-container.dark {
#   --body-background-fill: #F5F1E6 !important;
#   --background-fill-primary: #FAF7F0 !important;
#   --background-fill-secondary: #EFEAD9 !important;
#   --block-background-fill: #FAF7F0 !important;
#   --input-background-fill: #FAF7F0 !important;
#   --panel-background-fill: #FAF7F0 !important;
#   --body-text-color: #1F2421 !important;
#   --block-label-text-color: #FFFFFF !important;
#   --block-title-text-color: #1F2421 !important;
#   --border-color-primary: #0F5C6E !important;
#   --color-accent: #C76A00 !important;
#   --button-primary-background-fill: #6E3A0C !important;
#   --button-primary-background-fill-hover: #532B08 !important;
#   --button-primary-text-color: #FAF7F0 !important;
#   --table-even-background-fill: #FAF7F0 !important;
#   --table-odd-background-fill: #F5F1E6 !important;
#   --bg-page: #F5F1E6;
#   --bg-sheet: #FAF7F0;
#   --ink: #1F2421;
#   --muted: #525954;
#   --teal: #0F5C6E;
#   --amber: #C76A00;
#   --brown: #6E3A0C;
#   --rule: #D8D1C2;
#   --ok-bg: #E6F2EA;
#   --ok-fg: #1B5E3A;
#   --ok-bd: #8EC0A3;
#   --warn-bg: #FDF3E2;
#   --warn-fg: #8A4B08;
#   --warn-bd: #E2B86B;
#   --fake-bg: #FAE8E5;
#   --fake-fg: #991B1B;
#   --fake-bd: #DF9E94;
# }

# html, body, .gradio-container, .main, .wrap {
#   background: var(--bg-page) !important;
#   color: var(--ink) !important;
#   font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
# }

# .gradio-container {
#   max-width: 1080px !important;
#   margin: 0 auto !important;
#   padding-top: 14px !important;
# }

# .gradio-container .column,
# .gradio-container .block,
# .gradio-container .html-container {
#   min-width: 0 !important;
#   overflow-wrap: anywhere !important;
# }

# /* Header card matching screenshot */
# .cs-header {
#   background: var(--bg-sheet);
#   border: 1px solid var(--rule);
#   border-radius: 10px;
#   padding: 20px 24px;
#   margin-bottom: 14px;
# }

# .cs-title {
#   font-family: 'Newsreader', Georgia, serif !important;
#   font-size: clamp(28px, 3.6vw, 38px) !important;
#   font-weight: 700 !important;
#   line-height: 1.15 !important;
#   color: var(--ink) !important;
#   margin: 0 0 8px !important;
# }

# .cs-sub {
#   margin: 0 0 12px !important;
#   color: var(--muted) !important;
#   font-size: 15px !important;
#   line-height: 1.45 !important;
# }

# .cs-privacy {
#   display: inline-block;
#   background: #F3E3BE;
#   color: #3E2A0E;
#   font-size: 12.5px;
#   font-weight: 600;
#   padding: 4px 12px;
#   border-radius: 999px;
#   border: 1px solid #DEC48C;
# }

# /* Tabs */
# .gradio-container .tab-nav {
#   border-bottom: 1px solid var(--rule) !important;
#   gap: 8px !important;
#   margin-bottom: 14px !important;
# }

# .gradio-container .tab-nav button {
#   font-family: 'Plus Jakarta Sans', sans-serif !important;
#   font-weight: 600 !important;
#   color: var(--muted) !important;
#   background: transparent !important;
#   border: none !important;
#   border-bottom: 3px solid transparent !important;
#   border-radius: 0 !important;
#   padding: 10px 14px !important;
# }

# .gradio-container .tab-nav button.selected {
#   color: var(--amber) !important;
#   border-bottom: 3px solid var(--amber) !important;
# }

# /* Teal-framed form panel & amber floating labels */
# .cs-form-panel {
#   background: var(--bg-sheet) !important;
#   border: 2.5px solid var(--teal) !important;
#   border-radius: 10px !important;
#   padding: 18px !important;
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
#   background: var(--amber) !important;
#   color: #FFFFFF !important;
#   font-weight: 600 !important;
#   font-size: 13px !important;
#   padding: 3px 10px !important;
#   border-radius: 5px !important;
#   display: inline-block !important;
#   margin-bottom: 6px !important;
# }

# .cs-form-panel textarea,
# .cs-form-panel input[type="text"] {
#   background: var(--bg-sheet) !important;
#   color: var(--ink) !important;
#   border: 1.5px solid #C8BFA9 !important;
#   border-radius: 8px !important;
#   font-size: 14.5px !important;
# }

# .cs-form-panel textarea:focus,
# .cs-form-panel input[type="text"]:focus {
#   border-color: var(--teal) !important;
#   outline: none !important;
# }

# /* Brown primary CTA */
# .gradio-container button.primary {
#   background: var(--brown) !important;
#   color: var(--bg-sheet) !important;
#   border: none !important;
#   border-radius: 8px !important;
#   font-weight: 600 !important;
#   font-size: 15px !important;
#   padding: 12px 18px !important;
#   width: 100% !important;
# }

# .gradio-container button.primary:hover {
#   background: #532B08 !important;
# }

# /* Examples table */
# .gradio-container .examples-table {
#   background: var(--bg-sheet) !important;
#   border: 1px solid var(--rule) !important;
#   border-radius: 8px !important;
# }

# /* Summary & Cards */
# .cs-summary {
#   background: var(--bg-sheet);
#   border: 1.5px solid var(--teal);
#   border-radius: 10px;
#   padding: 14px 18px;
#   margin-bottom: 12px;
#   display: flex;
#   flex-wrap: wrap;
#   align-items: center;
#   justify-content: space-between;
#   gap: 10px;
# }

# .cs-summary-total {
#   font-family: 'Newsreader', Georgia, serif;
#   font-size: 20px;
#   font-weight: 700;
#   color: var(--ink);
# }

# .cs-badges {
#   display: flex;
#   flex-wrap: wrap;
#   gap: 8px;
# }

# .cs-badge {
#   display: inline-flex;
#   align-items: center;
#   gap: 6px;
#   padding: 4px 11px;
#   border-radius: 999px;
#   font-size: 13px;
#   font-weight: 600;
#   border: 1px solid transparent;
# }

# .verdict-verified { background: var(--ok-bg); color: var(--ok-fg); border-color: var(--ok-bd); }
# .verdict-warn { background: var(--warn-bg); color: var(--warn-fg); border-color: var(--warn-bd); }
# .verdict-fake { background: var(--fake-bg); color: var(--fake-fg); border-color: var(--fake-bd); }

# .cs-card {
#   background: var(--bg-sheet);
#   border: 1px solid var(--rule);
#   border-left: 4px solid var(--teal);
#   border-radius: 8px;
#   padding: 16px 18px;
#   margin-bottom: 12px;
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

# .cs-index {
#   font-size: 12px;
#   font-weight: 700;
#   letter-spacing: 0.08em;
#   text-transform: uppercase;
#   color: var(--muted);
# }

# .cs-card-title {
#   font-family: 'Newsreader', Georgia, serif;
#   font-size: 19px;
#   font-weight: 600;
#   line-height: 1.3;
#   color: var(--ink);
#   margin: 0 0 10px;
# }

# .cs-rows { display: grid; gap: 6px; font-size: 14px; line-height: 1.48; }
# .cs-label { font-weight: 700; color: var(--muted); margin-right: 4px; }

# .cs-quote {
#   margin-top: 12px;
#   padding: 10px 14px;
#   background: var(--bg-page);
#   border-left: 3px solid var(--amber);
#   border-radius: 0 6px 6px 0;
#   font-size: 14px;
#   color: var(--ink);
# }

# .cs-link {
#   color: var(--teal);
#   font-weight: 600;
#   text-decoration: underline;
#   word-break: break-all;
# }

# .cs-notice, .cs-grounded {
#   background: var(--bg-sheet);
#   border: 1px solid var(--rule);
#   border-radius: 10px;
#   padding: 16px 18px;
#   color: var(--ink);
#   font-size: 14.5px;
# }

# .cs-grounded h3 {
#   font-family: 'Newsreader', Georgia, serif;
#   font-size: 20px;
#   margin: 0 0 10px;
# }

# .cs-grounded ol { padding-left: 20px; margin: 8px 0 14px; }
# .cs-grounded li { margin-bottom: 8px; line-height: 1.48; }

# .cs-footer {
#   margin-top: 14px;
#   padding: 12px 16px;
#   border-top: 1px solid var(--rule);
#   color: var(--muted);
#   font-size: 13px;
#   text-align: center;
# }
# """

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


# with gr.Blocks(title="CiteSure AI", css=PAPER_CSS) as demo:
#     gr.HTML(
#         '<header class="cs-header">'
#         '<h1 class="cs-title">CiteSure AI</h1>'
#         '<p class="cs-sub">'
#         "Paste a chatbot's answer with its references. The databases (Crossref, OpenAlex) decide whether each "
#         "paper exists; the LLM only reads abstracts and explains."
#         "</p>"
#         '<span class="cs-privacy">Nothing you type is stored.</span>'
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

#--------4meeee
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

# PASTEL_CSS = """
# @import url('https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,600;0,6..72,700;1,6..72,400&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

# :root, .dark, body, body.dark, .gradio-container, .gradio-container.dark {
#   --body-background-fill: transparent !important;
#   --background-fill-primary: rgba(255, 250, 247, 0.92) !important;
#   --background-fill-secondary: rgba(245, 206, 199, 0.50) !important;
#   --block-background-fill: rgba(255, 250, 247, 0.92) !important;
#   --input-background-fill: #FFFBF8 !important;
#   --panel-background-fill: rgba(255, 250, 247, 0.92) !important;
#   --body-text-color: #3A2E2B !important;
#   --block-label-text-color: #3A2E2B !important;
#   --block-title-text-color: #3A2E2B !important;
#   --border-color-primary: #C6C09C !important;
#   --color-accent: #E79796 !important;
#   --button-primary-background-fill: #E79796 !important;
#   --button-primary-background-fill-hover: #FFB284 !important;
#   --button-primary-text-color: #2E211E !important;
#   --table-even-background-fill: #FFFBF8 !important;
#   --table-odd-background-fill: #FDECE8 !important;

#   --blush: #F5CEC7;
#   --rose: #E79796;
#   --peach: #FFC98B;
#   --apricot: #FFB284;
#   --sage: #C6C09C;

#   --bg-card: rgba(255, 251, 248, 0.92);
#   --ink: #3A2E2B;
#   --muted: #6E5D58;
#   --rule: #E4CFC7;

#   --ok-bg: #ECEAD9;
#   --ok-fg: #4B4A2E;
#   --ok-bd: #C6C09C;

#   --warn-bg: #FFF0D9;
#   --warn-fg: #7D4E12;
#   --warn-bd: #FFC98B;

#   --fake-bg: #FDE7E7;
#   --fake-fg: #873231;
#   --fake-bd: #E79796;
# }

# html, body, .gradio-container, .main, .wrap {
#   background: linear-gradient(135deg, #F5CEC7 0%, #FFF3EA 38%, #FBE2C6 72%, #E5E1CA 100%) !important;
#   background-attachment: fixed !important;
#   color: var(--ink) !important;
#   font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
# }

# .gradio-container {
#   max-width: 1080px !important;
#   margin: 0 auto !important;
#   padding-top: 14px !important;
# }

# .gradio-container .column,
# .gradio-container .block,
# .gradio-container .html-container {
#   min-width: 0 !important;
#   overflow-wrap: anywhere !important;
# }

# .cs-header {
#   background: var(--bg-card);
#   border: 1.5px solid var(--rule);
#   border-top: 5px solid var(--rose);
#   border-radius: 14px;
#   padding: 20px 24px;
#   margin-bottom: 14px;
#   box-shadow: 0 6px 18px rgba(120, 82, 74, 0.08);
# }

# .cs-title {
#   font-family: 'Newsreader', Georgia, serif !important;
#   font-size: clamp(28px, 3.6vw, 38px) !important;
#   font-weight: 700 !important;
#   line-height: 1.15 !important;
#   color: var(--ink) !important;
#   margin: 0 0 8px !important;
# }

# .cs-sub {
#   margin: 0 !important;
#   color: var(--muted) !important;
#   font-size: 15px !important;
#   line-height: 1.45 !important;
# }

# /* Tabs */
# .gradio-container .tab-nav {
#   border-bottom: 1.5px solid var(--rule) !important;
#   gap: 8px !important;
#   margin-bottom: 14px !important;
# }

# .gradio-container .tab-nav button {
#   font-family: 'Plus Jakarta Sans', sans-serif !important;
#   font-weight: 600 !important;
#   color: var(--muted) !important;
#   background: transparent !important;
#   border: none !important;
#   border-bottom: 3px solid transparent !important;
#   border-radius: 0 !important;
#   padding: 10px 14px !important;
# }

# .gradio-container .tab-nav button.selected {
#   color: #873231 !important;
#   border-bottom: 3px solid var(--rose) !important;
# }

# /* Sage-framed form card with peach pill labels */
# .cs-form-panel {
#   background: var(--bg-card) !important;
#   border: 2.5px solid var(--sage) !important;
#   border-radius: 14px !important;
#   padding: 18px !important;
#   box-shadow: 0 6px 18px rgba(120, 82, 74, 0.07) !important;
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
#   background: var(--peach) !important;
#   color: #3A2E2B !important;
#   font-weight: 700 !important;
#   font-size: 13px !important;
#   padding: 4px 11px !important;
#   border-radius: 999px !important;
#   display: inline-block !important;
#   margin-bottom: 6px !important;
# }

# .cs-form-panel textarea,
# .cs-form-panel input[type="text"] {
#   background: #FFFBF8 !important;
#   color: var(--ink) !important;
#   border: 1.5px solid var(--rule) !important;
#   border-radius: 10px !important;
#   font-size: 14.5px !important;
# }

# .cs-form-panel textarea:focus,
# .cs-form-panel input[type="text"]:focus {
#   border-color: var(--apricot) !important;
#   box-shadow: 0 0 0 3px rgba(255, 178, 132, 0.25) !important;
#   outline: none !important;
# }

# /* Primary CTA */
# .gradio-container button.primary {
#   background: linear-gradient(90deg, #E79796 0%, #FFB284 100%) !important;
#   color: #2E211E !important;
#   border: none !important;
#   border-radius: 10px !important;
#   font-weight: 700 !important;
#   font-size: 15px !important;
#   padding: 12px 18px !important;
#   width: 100% !important;
#   box-shadow: 0 4px 12px rgba(231, 151, 150, 0.35) !important;
# }

# .gradio-container button.primary:hover {
#   background: linear-gradient(90deg, #FFB284 0%, #FFC98B 100%) !important;
#   color: #2E211E !important;
# }

# /* Examples table + high-contrast hover fix */
# .gradio-container .examples-table,
# .gradio-container .examples-table table,
# .gradio-container .examples-table .table-wrap {
#   background: var(--bg-card) !important;
#   color: var(--ink) !important;
#   border-color: var(--rule) !important;
#   border-radius: 10px !important;
# }

# .gradio-container .examples-table tbody tr,
# .gradio-container .examples-table tbody tr td,
# .gradio-container .examples-table .gallery-item {
#   background: #FFFBF8 !important;
#   color: var(--ink) !important;
# }

# .gradio-container .examples-table tbody tr:hover,
# .gradio-container .examples-table tbody tr:hover td,
# .gradio-container .examples-table tbody tr td:hover,
# .gradio-container .examples-table .gallery-item:hover {
#   background: #F5CEC7 !important;
#   color: #2E211E !important;
# }

# .gradio-container .examples-table tbody tr:hover *,
# .gradio-container .examples-table .gallery-item:hover * {
#   color: #2E211E !important;
# }

# /* Summary & Cards */
# .cs-summary {
#   background: var(--bg-card);
#   border: 1.5px solid var(--sage);
#   border-radius: 12px;
#   padding: 14px 18px;
#   margin-bottom: 12px;
#   display: flex;
#   flex-wrap: wrap;
#   align-items: center;
#   justify-content: space-between;
#   gap: 10px;
# }

# .cs-summary-total {
#   font-family: 'Newsreader', Georgia, serif;
#   font-size: 20px;
#   font-weight: 700;
#   color: var(--ink);
# }

# .cs-badges {
#   display: flex;
#   flex-wrap: wrap;
#   gap: 8px;
# }

# .cs-badge {
#   display: inline-flex;
#   align-items: center;
#   gap: 6px;
#   padding: 4px 12px;
#   border-radius: 999px;
#   font-size: 13px;
#   font-weight: 600;
#   border: 1px solid transparent;
# }

# .verdict-verified { background: var(--ok-bg); color: var(--ok-fg); border-color: var(--ok-bd); }
# .verdict-warn { background: var(--warn-bg); color: var(--warn-fg); border-color: var(--warn-bd); }
# .verdict-fake { background: var(--fake-bg); color: var(--fake-fg); border-color: var(--fake-bd); }

# .cs-card {
#   background: var(--bg-card);
#   border: 1px solid var(--rule);
#   border-left: 5px solid var(--sage);
#   border-radius: 12px;
#   padding: 16px 18px;
#   margin-bottom: 12px;
#   box-shadow: 0 4px 12px rgba(120, 82, 74, 0.05);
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

# .cs-index {
#   font-size: 12px;
#   font-weight: 700;
#   letter-spacing: 0.08em;
#   text-transform: uppercase;
#   color: var(--muted);
# }

# .cs-card-title {
#   font-family: 'Newsreader', Georgia, serif;
#   font-size: 19px;
#   font-weight: 600;
#   line-height: 1.3;
#   color: var(--ink);
#   margin: 0 0 10px;
# }

# .cs-rows { display: grid; gap: 6px; font-size: 14px; line-height: 1.48; }
# .cs-label { font-weight: 700; color: var(--muted); margin-right: 4px; }

# .cs-quote {
#   margin-top: 12px;
#   padding: 10px 14px;
#   background: #FDECE8;
#   border-left: 4px solid var(--rose);
#   border-radius: 0 8px 8px 0;
#   font-size: 14px;
#   color: var(--ink);
# }

# .cs-link {
#   color: #873231;
#   font-weight: 600;
#   text-decoration: underline;
#   word-break: break-all;
# }

# .cs-notice, .cs-grounded {
#   background: var(--bg-card);
#   border: 1.5px solid var(--rule);
#   border-radius: 12px;
#   padding: 16px 18px;
#   color: var(--ink);
#   font-size: 14.5px;
# }

# .cs-grounded h3 {
#   font-family: 'Newsreader', Georgia, serif;
#   font-size: 20px;
#   margin: 0 0 10px;
# }

# .cs-grounded ol { padding-left: 20px; margin: 8px 0 14px; }
# .cs-grounded li { margin-bottom: 8px; line-height: 1.48; }

# .cs-footer {
#   margin-top: 14px;
#   padding: 12px 16px;
#   border-top: 1px solid var(--rule);
#   color: var(--muted);
#   font-size: 13px;
#   text-align: center;
# }
# """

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


# with gr.Blocks(title="CiteSure AI", css=PASTEL_CSS) as demo:
#     gr.HTML(
#         '<header class="cs-header">'
#         '<h1 class="cs-title">CiteSure AI</h1>'
#         '<p class="cs-sub">'
#         "Paste a chatbot's answer with its references. The databases (Crossref, OpenAlex) decide whether each "
#         "paper exists; the LLM only reads abstracts and explains."
#         "</p>"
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
#-------5 meee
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

LOGO_SVG = """<svg class="cs-logo-svg" viewBox="0 0 120 92" width="76" height="58" aria-hidden="true">
  <path d="M12 22 C28 16, 48 18, 60 30 C72 18, 92 16, 108 22 L108 68 C92 63, 72 65, 60 77 C48 65, 28 63, 12 68 Z"
        fill="none" stroke="#9D9672" stroke-width="5.5" stroke-linejoin="round"/>
  <path d="M60 30 L60 77" fill="none" stroke="#9D9672" stroke-width="5" stroke-linecap="round"/>
  <path d="M22 33 C34 29, 46 31, 53 38" fill="none" stroke="#9D9672" stroke-width="3.2" stroke-linecap="round" opacity="0.8"/>
  <path d="M98 33 C86 29, 74 31, 67 38" fill="none" stroke="#9D9672" stroke-width="3.2" stroke-linecap="round" opacity="0.8"/>
  <circle cx="64" cy="52" r="16.5" fill="rgba(255, 248, 242, 0.72)" stroke="#B76A68" stroke-width="5.5"/>
  <path d="M57.5 52.5 L62.5 57.5 L71.5 47.5" fill="none" stroke="#B76A68" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
  <line x1="76.5" y1="64.5" x2="92" y2="80" stroke="#B76A68" stroke-width="7.5" stroke-linecap="round"/>
</svg>"""

GLASS_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Newsreader:wght@600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

:root, .dark, body, body.dark, .gradio-container, .gradio-container.dark {
  --body-background-fill: transparent !important;
  --background-fill-primary: rgba(255, 249, 244, 0.58) !important;
  --background-fill-secondary: rgba(245, 206, 199, 0.42) !important;
  --block-background-fill: rgba(255, 249, 244, 0.58) !important;
  --input-background-fill: rgba(255, 251, 247, 0.74) !important;
  --panel-background-fill: rgba(255, 249, 244, 0.58) !important;
  --body-text-color: #382B28 !important;
  --block-label-text-color: #382B28 !important;
  --block-title-text-color: #382B28 !important;
  --border-color-primary: rgba(255, 255, 255, 0.82) !important;
  --color-accent: #E79796 !important;
  --button-primary-background-fill: #E79796 !important;
  --button-primary-background-fill-hover: #FFB284 !important;
  --button-primary-text-color: #2E211E !important;
  --table-even-background-fill: rgba(255, 250, 246, 0.65) !important;
  --table-odd-background-fill: rgba(245, 206, 199, 0.36) !important;

  --blush: #F5CEC7;
  --rose: #E79796;
  --peach: #FFC98B;
  --apricot: #FFB284;
  --sage: #C6C09C;

  --glass-bg: rgba(255, 249, 244, 0.58);
  --glass-bg-strong: rgba(255, 251, 247, 0.76);
  --glass-border: rgba(255, 255, 255, 0.84);
  --glass-shadow: 0 12px 32px rgba(124, 84, 74, 0.14), inset 0 1px 0 rgba(255, 255, 255, 0.85);
  --ink: #382B28;
  --muted: #695752;
  --rule: rgba(198, 192, 156, 0.55);

  --ok-bg: rgba(226, 224, 198, 0.82);
  --ok-fg: #454629;
  --ok-bd: rgba(198, 192, 156, 0.95);

  --warn-bg: rgba(255, 226, 184, 0.84);
  --warn-fg: #7A4B11;
  --warn-bd: rgba(255, 201, 139, 0.95);

  --fake-bg: rgba(245, 206, 199, 0.86);
  --fake-fg: #843130;
  --fake-bd: rgba(231, 151, 150, 0.95);
}

html, body, gradio-app, .gradio-container, .main, .wrap {
  background:
    radial-gradient(circle at 8% 14%, rgba(245, 206, 199, 0.92) 0%, transparent 46%),
    radial-gradient(circle at 68% 10%, rgba(255, 201, 139, 0.88) 0%, transparent 44%),
    radial-gradient(circle at 88% 72%, rgba(198, 192, 156, 0.86) 0%, transparent 48%),
    radial-gradient(circle at 22% 88%, rgba(255, 178, 132, 0.82) 0%, transparent 48%),
    linear-gradient(135deg, #F5CEC7 0%, #FFF3EA 42%, #FFC98B 76%, #C6C09C 100%) !important;
  background-attachment: fixed !important;
  color: var(--ink) !important;
  font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

.gradio-container {
  max-width: 1080px !important;
  margin: 0 auto !important;
  padding-top: 18px !important;
  padding-bottom: 28px !important;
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
  gap: 20px;
  background: var(--glass-bg);
  backdrop-filter: blur(18px) saturate(145%);
  -webkit-backdrop-filter: blur(18px) saturate(145%);
  border: 1.5px solid var(--glass-border);
  border-radius: 20px;
  padding: 22px 26px;
  margin-bottom: 16px;
  box-shadow: var(--glass-shadow);
  overflow: hidden;
}

.cs-header::before {
  content: "";
  position: absolute;
  inset: 0 0 auto 0;
  height: 4px;
  background: linear-gradient(90deg, var(--sage) 0%, var(--peach) 52%, var(--rose) 100%);
  opacity: 0.9;
}

.cs-logo-wrap {
  flex: 0 0 auto;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 6px 8px;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.35);
  border: 1px solid rgba(255, 255, 255, 0.65);
}

.cs-logo-svg {
  display: block;
  filter: drop-shadow(0 3px 8px rgba(132, 49, 48, 0.14));
}

.cs-header-copy { min-width: 0; }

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

.gradio-container .tab-nav {
  border-bottom: 1.5px solid rgba(255, 255, 255, 0.65) !important;
  gap: 8px !important;
  margin-bottom: 14px !important;
}

.gradio-container .tab-nav button {
  font-family: 'Plus Jakarta Sans', sans-serif !important;
  font-weight: 600 !important;
  color: var(--muted) !important;
  background: rgba(255, 249, 244, 0.38) !important;
  backdrop-filter: blur(10px) !important;
  border: 1px solid rgba(255, 255, 255, 0.55) !important;
  border-bottom: 3px solid transparent !important;
  border-radius: 12px 12px 0 0 !important;
  padding: 10px 16px !important;
}

.gradio-container .tab-nav button.selected {
  color: #843130 !important;
  background: var(--glass-bg-strong) !important;
  border-color: var(--glass-border) !important;
  border-bottom: 3px solid var(--rose) !important;
}

.cs-form-panel {
  background: var(--glass-bg) !important;
  backdrop-filter: blur(18px) saturate(145%) !important;
  -webkit-backdrop-filter: blur(18px) saturate(145%) !important;
  border: 1.5px solid var(--glass-border) !important;
  outline: 2px solid rgba(198, 192, 156, 0.65) !important;
  border-radius: 18px !important;
  padding: 20px !important;
  box-shadow: var(--glass-shadow) !important;
}

.cs-form-panel .block {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  padding: 0 !important;
  margin-bottom: 14px !important;
}

.cs-form-panel label span,
.cs-form-panel .block-label {
  background: rgba(255, 201, 139, 0.88) !important;
  color: #382B28 !important;
  font-weight: 700 !important;
  font-size: 13px !important;
  padding: 4px 12px !important;
  border-radius: 999px !important;
  border: 1px solid rgba(255, 255, 255, 0.75) !important;
  display: inline-block !important;
  margin-bottom: 6px !important;
}

.cs-form-panel textarea,
.cs-form-panel input[type="text"] {
  background: var(--glass-bg-strong) !important;
  backdrop-filter: blur(10px) !important;
  color: var(--ink) !important;
  border: 1.5px solid rgba(255, 255, 255, 0.85) !important;
  border-radius: 12px !important;
  font-size: 14.5px !important;
}

.cs-form-panel textarea:focus,
.cs-form-panel input[type="text"]:focus {
  border-color: var(--apricot) !important;
  box-shadow: 0 0 0 3px rgba(255, 178, 132, 0.35) !important;
  outline: none !important;
}

.gradio-container button.primary {
  background: linear-gradient(110deg, rgba(231, 151, 150, 0.92) 0%, rgba(255, 178, 132, 0.94) 100%) !important;
  color: #2E211E !important;
  border: 1px solid rgba(255, 255, 255, 0.78) !important;
  border-radius: 12px !important;
  font-weight: 700 !important;
  font-size: 15px !important;
  padding: 12px 18px !important;
  width: 100% !important;
  box-shadow: 0 8px 20px rgba(183, 106, 104, 0.25) !important;
}

.gradio-container button.primary:hover {
  background: linear-gradient(110deg, rgba(255, 178, 132, 0.96) 0%, rgba(255, 201, 139, 0.96) 100%) !important;
  color: #2E211E !important;
}

.gradio-container .examples-table,
.gradio-container .examples-table table,
.gradio-container .examples-table .table-wrap,
.gradio-container [data-testid="examples"] table,
.gradio-container .gradio-examples table {
  background: var(--glass-bg) !important;
  backdrop-filter: blur(14px) !important;
  color: var(--ink) !important;
  border: 1.5px solid var(--glass-border) !important;
  border-radius: 14px !important;
  box-shadow: var(--glass-shadow) !important;
}

.gradio-container .examples-table tbody tr,
.gradio-container .examples-table tbody tr td,
.gradio-container .examples-table .gallery-item,
.gradio-container [data-testid="examples"] tbody tr,
.gradio-container [data-testid="examples"] tbody tr td {
  background: rgba(255, 250, 246, 0.65) !important;
  color: var(--ink) !important;
}

.gradio-container .examples-table tbody tr:hover,
.gradio-container .examples-table tbody tr:hover td,
.gradio-container .examples-table tbody tr td:hover,
.gradio-container .examples-table .gallery-item:hover,
.gradio-container [data-testid="examples"] tbody tr:hover,
.gradio-container [data-testid="examples"] tbody tr:hover td,
.gradio-container [data-testid="examples"] button:hover {
  background: rgba(198, 192, 156, 0.88) !important;
  background-color: rgba(198, 192, 156, 0.88) !important;
  color: #2E211E !important;
}

.gradio-container .examples-table tbody tr:hover *,
.gradio-container .examples-table .gallery-item:hover *,
.gradio-container [data-testid="examples"] tbody tr:hover *,
.gradio-container [data-testid="examples"] button:hover * {
  color: #2E211E !important;
}

.cs-summary {
  background: var(--glass-bg);
  backdrop-filter: blur(16px) saturate(140%);
  -webkit-backdrop-filter: blur(16px) saturate(140%);
  border: 1.5px solid var(--glass-border);
  border-radius: 16px;
  padding: 15px 20px;
  margin-bottom: 12px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  box-shadow: var(--glass-shadow);
}

.cs-summary-total { font-family: 'Newsreader', Georgia, serif; font-size: 20px; font-weight: 700; color: var(--ink); }
.cs-badges { display: flex; flex-wrap: wrap; gap: 8px; }

.cs-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 12px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 600;
  border: 1px solid transparent;
  backdrop-filter: blur(8px);
}

.verdict-verified { background: var(--ok-bg); color: var(--ok-fg); border-color: var(--ok-bd); }
.verdict-warn { background: var(--warn-bg); color: var(--warn-fg); border-color: var(--warn-bd); }
.verdict-fake { background: var(--fake-bg); color: var(--fake-fg); border-color: var(--fake-bd); }

.cs-card {
  background: var(--glass-bg);
  backdrop-filter: blur(16px) saturate(140%);
  -webkit-backdrop-filter: blur(16px) saturate(140%);
  border: 1.5px solid var(--glass-border);
  border-left: 5px solid var(--sage);
  border-radius: 16px;
  padding: 16px 20px;
  margin-bottom: 12px;
  box-shadow: var(--glass-shadow);
}

.cs-card-top {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 8px;
  padding-bottom: 8px;
  border-bottom: 1px dashed var(--rule);
}

.cs-index { font-size: 12px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); }
.cs-card-title { font-family: 'Newsreader', Georgia, serif; font-size: 19px; font-weight: 600; line-height: 1.3; color: var(--ink); margin: 0 0 10px; }
.cs-rows { display: grid; gap: 6px; font-size: 14px; line-height: 1.48; }
.cs-label { font-weight: 700; color: var(--muted); margin-right: 4px; }

.cs-quote {
  margin-top: 12px;
  padding: 10px 14px;
  background: rgba(245, 206, 199, 0.48);
  border-left: 4px solid var(--rose);
  border-radius: 0 10px 10px 0;
  font-size: 14px;
  color: var(--ink);
}

.cs-link { color: #843130; font-weight: 600; text-decoration: underline; word-break: break-all; }

.cs-notice, .cs-grounded {
  background: var(--glass-bg);
  backdrop-filter: blur(16px) saturate(140%);
  -webkit-backdrop-filter: blur(16px) saturate(140%);
  border: 1.5px solid var(--glass-border);
  border-radius: 16px;
  padding: 16px 20px;
  color: var(--ink);
  font-size: 14.5px;
  box-shadow: var(--glass-shadow);
}

.cs-grounded h3 { font-family: 'Newsreader', Georgia, serif; font-size: 20px; margin: 0 0 10px; }
.cs-grounded ol { padding-left: 20px; margin: 8px 0 14px; }
.cs-grounded li { margin-bottom: 8px; line-height: 1.48; }

.cs-footer {
  margin-top: 14px;
  padding: 12px 16px;
  background: rgba(255, 249, 244, 0.46);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.65);
  border-radius: 12px;
  color: var(--muted);
  font-size: 13px;
  text-align: center;
}

@media (max-width: 640px) {
  .cs-header { flex-direction: column; align-items: flex-start; gap: 12px; padding: 18px; }
}
"""

HEAD_STYLE = f"<style>{GLASS_CSS}</style>"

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
    border = "border-left: 4px solid var(--fake-fg);" if is_error else ""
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