"""ui_extras.py - extra tabs for the web app. Adds three tabs without touching your existing ones.

In app.py, inside the `with gr.Blocks(...) as demo:` block, after your last tab, add these two lines:

    import ui_extras
    ui_extras.add_tabs()

Tabs added:
- Check in your language - same check as the main tab, with the explanations written in Hindi or Marathi
- Stress-test a chatbot  - live "break the machine" demo: the LLM cites papers from memory, every citation is checked
- Evidence               - shows the latest saved results from evaluate.py
"""
import html
import os

import gradio as gr
import requests

import sys
cs_app = sys.modules["__main__"]
import llm
import verifier

DB_ERROR = "⚠️ Could not reach the scholarly databases. Please try again in a minute."


def _esc(val):
    return html.escape(str(val or ""))


def _render_stress_cards(results):
    if not results:
        return cs_app._render_notice(
            "No citations were returned from memory for that topic."
        )

    flagged = sum(1 for r in results if r.get("verdict") != "Verified")
    counts = {}
    for r in results:
        v = r.get("verdict", "Error")
        counts[v] = counts.get(v, 0) + 1

    badges_html = "".join(
        f'<span class="cs-badge {cs_app.VERDICT_META.get(k, {"cls": "verdict-warn"})["cls"]}">'
        f'{_esc(cs_app.VERDICT_META.get(k, {"icon": "•"})["icon"])} {v} {_esc(k)}</span>'
        for k, v in counts.items()
    )

    parts = [
        '<div class="cs-summary">',
        f'<div class="cs-summary-total">{len(results)} citation(s) checked · {flagged} flagged</div>',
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
            rows.append(
                f'<div class="cs-row"><span class="cs-label">Corrected DOI:</span> '
                f'<a class="cs-link" href="{link}" target="_blank" rel="noopener">{doi}</a></div>'
            )
        if r.get("label") and r["label"] != "cannot_tell":
            rel_text = cs_app.RELEVANCE.get(r["label"], r["label"])
            reason = f". {r['reason']}" if r.get("reason") else ""
            rows.append(
                f'<div class="cs-row"><span class="cs-label">Does it answer the topic?</span> '
                f'{_esc(rel_text + reason)}</div>'
            )
        elif r.get("note"):
            rows.append(f'<div class="cs-row">{_esc(r["note"])}</div>')

        quote_html = ""
        if r.get("explanation"):
            quote_html = f'<div class="cs-quote">{_esc(r["explanation"])}</div>'

        parts.append(
            '<article class="cs-card">'
            '<div class="cs-card-top">'
            f'<span class="cs-index">Reference #{i}</span>'
            f'{cs_app._verdict_badge(r.get("verdict"))}'
            "</div>"
            f'<h3 class="cs-card-title">{_esc(r.get("title"))}</h3>'
            f'<div class="cs-rows">{"".join(rows)}</div>'
            f"{quote_html}"
            "</article>"
        )

    parts.append(f'<div class="cs-footer">{_esc(verifier.method_note())}</div>')
    return "\n".join(parts)


def check_in_language(question, answer, language):
    if not (answer or "").strip():
        return cs_app._render_notice("Paste a chatbot answer that includes references.")
    try:
        results = verifier.verify_answer((question or "").strip(), answer, language)
        rendered = cs_app.render(results)
        return rendered.replace(
            cs_app.DISCLAIMER_HTML,
            f'<div class="cs-footer">{_esc(verifier.method_note())}</div>',
        )
    except llm.LLMError as e:
        return cs_app._render_notice(f"⚠️ {e}", is_error=True)
    except requests.RequestException:
        return cs_app._render_notice(DB_ERROR, is_error=True)


def stress(topic):
    topic_clean = (topic or "").strip()
    if not topic_clean:
        return cs_app._render_notice("Type a topic first.")
    try:
        if hasattr(verifier, "stress_test"):
            return _render_stress_cards(verifier.stress_test(topic_clean))
        md = verifier.stress_markdown(topic_clean)
        return (
            '<div class="cs-grounded">'
            "<h3>Stress-test results</h3>"
            f'<pre class="cs-evidence-pre">{_esc(md)}</pre>'
            "</div>"
        )
    except llm.LLMError as e:
        return cs_app._render_notice(f"⚠️ {e}", is_error=True)
    except requests.RequestException:
        return cs_app._render_notice(DB_ERROR, is_error=True)


def evidence():
    path = os.path.join("results", "summary.txt")
    if not os.path.exists(path):
        return cs_app._render_notice(
            "No saved results yet. Run `python evaluate.py` first; the numbers will appear here."
        )
    with open(path, encoding="utf-8") as f:
        content = f.read()
    return (
        '<div class="cs-grounded">'
        "<h3>Latest evaluation results</h3>"
        f'<pre class="cs-evidence-pre">{_esc(content)}</pre>'
        "</div>"
    )


def add_tabs():
    with gr.Tab("Check in your language"):
        gr.HTML(
            '<div class="cs-tab-intro">'
            "Paste a chatbot's answer and pick a language. Every citation is checked against Crossref and "
            "OpenAlex, then explained in that language."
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
            lang = gr.Dropdown(
                list(verifier.LANGUAGES),
                value="हिन्दी (Hindi)",
                label="Explain in",
            )
            btn = gr.Button("Check citations", variant="primary")
        out = gr.HTML(
            value=cs_app._render_notice(
                "Run a check to see the summary and per-reference cards in your chosen language."
            )
        )
        btn.click(
            fn=lambda: cs_app._render_notice("Checking citations against Crossref & OpenAlex…"),
            outputs=out,
        ).then(check_in_language, [q, a, lang], out)

    with gr.Tab("Stress-test a chatbot"):
        gr.HTML(
            '<div class="cs-tab-intro">'
            "Type a topic. The model names papers from memory (no search), then every citation is checked "
            "against Crossref and OpenAlex."
            "</div>"
        )
        with gr.Column(elem_classes=["cs-form-panel"]):
            t = gr.Textbox(
                label="Topic",
                placeholder="e.g. microplastics in Ganga river sediments",
            )
            btn2 = gr.Button("Break it", variant="primary")
        out2 = gr.HTML(
            value=cs_app._render_notice(
                "Enter a topic and click Break it to see flagged citations."
            )
        )
        btn2.click(
            fn=lambda: cs_app._render_notice("Generating citations from memory and checking databases…"),
            outputs=out2,
        ).then(stress, t, out2)

    with gr.Tab("Evidence"):
        gr.HTML(
            '<div class="cs-tab-intro">'
            "View saved test results. They show how our checker performed compared with the AI alone, on a "
            "small set of citations."
            "</div>"
        )
        with gr.Column(elem_classes=["cs-form-panel"]):
            btn3 = gr.Button("Show latest results", variant="secondary")
        out3 = gr.HTML(
            value=cs_app._render_notice(
                "Click Show latest results to load results/summary.txt."
            )
        )
        btn3.click(
            fn=lambda: cs_app._render_notice("Loading saved evaluation results…"),
            outputs=out3,
        ).then(evidence, None, out3)