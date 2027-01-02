# CiteSure AI

**Catch the references your chatbot made up, before you cite them.**

**Team WeHallucinate**

*GHCI 27 Hackathon · Problem Statement 3: Break the Machine, Stress-Testing GenAI (verifier direction)*

Paste a chatbot's answer. CiteSure AI finds every citation, checks it against **Crossref, OpenAlex, PubMed and DOAJ**, explains what is wrong in plain language, offers the correct DOI when it can, and exports a PDF report. It can also rewrite the answer using only papers the databases returned.

> **The rule that keeps it honest:** databases decide whether a paper exists and supply every DOI. The LLM never decides existence and never writes a DOI. When it is unsure, or there is no abstract, the tool says so.
## Demonstration 


https://github.com/user-attachments/assets/b5756f05-bd66-45c8-9162-46e043e0a6aa



## Results at a glance

Benchmark of 40 papers: 10 fabricated or corrupted, 15 real from Indian journals, 15 real from international journals.

| Metric | CiteSure AI (databases only) | LLM alone |
| :--- | :---: | :---: |
| Bad citations caught | **10/10** | 4/10 |
| False alarms, real Indian-journal papers | **0/15** | 10/15 |
| False alarms, real international papers | **0/15** | 8/15 |

This is a small benchmark, and the checker was developed on the same citations it was first tested on. See [Evaluation](#evaluation) and [Limitations](#limitations).

## Contents

1. [Solution overview and key features](#1-solution-overview-and-key-features)
2. [Technology stack and system architecture](#2-technology-stack-and-system-architecture)
3. [GenAI models and components](#3-genai-models-and-components)
4. [Data sources and processing](#4-data-sources-and-processing)
5. [Security, privacy and responsible AI](#5-security-privacy-and-responsible-ai)
6. [Scalability and real-world application](#6-scalability-and-real-world-application)

Also: [Quick start](#quick-start) · [Evaluation](#evaluation) · [Limitations](#limitations) · [Project layout](#project-layout)

## 1. Solution overview and key features

### The problem

Chatbots invent or garble references, and students and researchers cite them.

In a small pilot, four chatbots gave **89 citations** on medical, economic and Indian topics. We checked 63 against official records. **10 were wrong or untraceable**, and all 10 were confirmed by hand.

| Web search | Citations given | Confirmed wrong |
| :--- | :---: | :---: |
| On | 57 | at least 2 |
| Off | 32 | at least 8 |

*Preliminary pilot figures, not statistical estimates. The checked sample was chosen by suspicion, so the true error rate is unknown.*

Two patterns stood out, and **a "does this DOI exist?" check passes both**:

- **Merged citations:** the title of one real paper attached to the DOI, authors and journal of another.
- **Fake DOIs that open unrelated papers:** a DOI cited for Ganga microplastics opened a study on lead in grass carp.

### Key features

| Failure | How CiteSure AI catches it |
| :--- | :--- |
| DOI opens an unrelated paper | The DOI's record shares almost no words with the cited title → **Likely fabricated** |
| Merged citation | Looks up the DOI and the title separately, shows both papers, offers the DOI matching the title |
| Wrong DOI, first author or journal | Field-by-field comparison with the official record → **Needs human check**, with a corrected DOI link |
| Real paper that doesn't support the claim | An LLM reads the official abstract and judges relevance to what the student asked |
| Student can't tell what is wrong | A two-sentence plain-language explanation built from the findings |
| Chatbot invents references | **Retrieve-then-cite:** answers only from papers retrieved from the database |

Every citation gets one of three verdicts, **Verified**, **Needs human check** or **Likely fabricated**, with a link to its source.

**Also in the app**

- **Check in your language:** explanations in Hindi or Marathi (labels and database facts stay in English).
- **Stress-test a chatbot:** the model names papers from memory and every one is checked live. One topic, one run: an illustration, not a benchmark.
- **Evidence:** the latest saved results from `evaluate.py`.
- **PDF report:** A4, generated locally with no API calls, with verdicts, flags, clickable DOI links and a corrected reference list that marks uncertain entries `[check manually]`.

## 2. Technology stack and system architecture

| Layer | Technology |
| :--- | :--- |
| Language | Python 3 |
| Web interface | Gradio |
| HTTP and APIs | `requests` |
| PDF reports | `fpdf2` |
| LLM providers | Groq (default) or Google Gemini |

### Architecture

```mermaid
flowchart TD
    A[Question + chatbot answer] --> B[LLM: extract citations and claims]
    B --> C{Tier 1: Crossref, then OpenAlex}
    C -- match --> E[Code: compare title, first author, year, journal, DOI]
    C -- both miss --> D[Tier 2: PubMed + DOAJ in parallel]
    D --> E
    E --> F[Verdict + re-checked DOI from the database]
    F --> G[LLM: relevance to claim + plain explanation]
    G --> H[Gradio UI and PDF report]
```

**Fix mode:** question → OpenAlex search → the LLM answers using **only** the retrieved abstracts, citing [1], [2].

<details>
<summary><b>Design detail: tiered hybrid lookup</b></summary>

We replaced a strict sequential waterfall with a tiered design.

| | Before | After |
| :--- | :--- | :--- |
| Lookup order | Crossref → OpenAlex → PubMed → DOAJ | Crossref → OpenAlex (on miss or mismatch), then PubMed + DOAJ in parallel only if both miss |
| Timeouts | 25 s, retry with backoff on `429` | 7 s, fail fast on `404` and `429` |
| Abstracts | Extra OpenAlex call after judging | Reuses the Tier 1 OpenAlex abstract; queries OpenAlex + PubMed only if Crossref has none |

Database answers are cached within a run, which saves free-tier calls on repeat checks.

</details>

## 3. GenAI models and components

| Use | Model |
| :--- | :--- |
| Live web app | `qwen/qwen3.8-27b` (Groq) |
| Saved benchmark | `openai/gpt-oss-120b` (Groq) |
| Alternative provider | Google Gemini |

All calls use temperature 0.

1. **Extraction:** turns free text in any citation style into structured citations and the claim each supports.
2. **Relevance judge:** labels the abstract `supports`, `partly`, `does_not_address` or `cannot_tell`.
3. **Explanation:** turns the findings into advice a student can act on.
4. **Retrieve-then-cite:** answers using only retrieved papers.

## 4. Data sources and processing

| Source | Used for |
| :--- | :--- |
| Crossref REST API | First lookup of citation records |
| OpenAlex API | Second lookup, abstracts, retrieve-then-cite search |
| PubMed E-utilities | Fallback lookup and abstracts |
| DOAJ API | Fallback lookup |

All four are free and need no account.

**Processing steps**

1. The LLM extracts each citation and the claim it supports.
2. Code looks up the DOI and title in the databases.
3. Code compares title, first author, year, journal and DOI, then assigns a verdict.
4. Any corrected DOI is taken from the database record and re-checked.
5. The abstract is fetched, and the LLM judges relevance and explains the findings.

**Evaluation data:** `benchmark_data.py` holds 40 labelled citations (10 bad, 15 real Indian-journal, 15 real international).

## 5. Security, privacy and responsible AI

- **No storage:** the web app does not save or log what users paste. Only the evaluation script logs, and only its own test data.
- **Keys stay out of code:** read from environment variables, and `.env` is in `.gitignore`.
- **What leaves your machine:** the pasted text and public abstracts go to the LLM provider, and citation details go to the four databases. **Do not paste personal data.** Some free tiers may use prompts to improve their products, so check your provider's terms.
- **Prompt injection:** pasted text and abstracts are treated as data. Verdicts and DOIs come from code, so injected text cannot change them. The worst case is a wrong explanation, which is why every verdict links to its source.
- **Fairness:** real papers from journals missing in the databases are marked for manual checking, never "fake". The evaluation compares false alarms on Indian and international journals.
- **Human in the loop:** this is a screening aid, not a final judgement.

## 6. Scalability and real-world application

For students and first-generation learners, early-career researchers, university libraries and anyone reviewing AI-assisted writing. Database lookups are free, LLM use grows with the number of citations, and PDF reports are generated locally.

**Why it scales:** the databases are not tied to one subject, so the method works for any field they cover.

**Next steps (not built yet):** expose the pipeline as an API, use a paid LLM tier to lift rate limits, and cache database results across sessions.

## Quick start

```bash
pip install -r requirements.txt
pip install fpdf2                           # for PDF reports

export CONTACT_EMAIL="you@example.com"      # sent politely to the scholarly databases
export GROQ_API_KEY="..."                   # free key from console.groq.com
export LLM_MODEL="qwen/qwen3.8-27b"         # optional model override
# Or use Gemini: export LLM_PROVIDER=gemini GEMINI_API_KEY="..."

python app.py                               # open the web app
```

```bash
python test_offline.py          # offline tests, no internet or key needed
python evaluate.py              # full evaluation (needs a key)
python evaluate.py --no-llm     # database checks only (Part A)
```

<details>
<summary><b>Run in Google Colab</b></summary>

Upload the files, run `!pip install -q requests gradio fpdf2`, set the environment variables (keep the key in Colab Secrets), then run:

```python
import app; app.demo.launch(share=True)
```

</details>

## Evaluation

The headline table above compares **Part A** (databases only) with **Part B** (LLM with no databases). Parts B and C used `openai/gpt-oss-120b`.

**Part C: before and after retrieve-then-cite**, across 5 test topics:

| Source of citations | Flagged by the checker |
| :--- | :---: |
| LLM from memory | 6/6 |
| Papers retrieved from OpenAlex | 0/15 |

Read this with care:

- Groq rate limits (`429`) meant only **2 of 5** memory-only calls returned usable citation lists. All 5 retrieval checks completed.
- The 0/15 is a **sanity check**: papers taken from a database are expected to be found in one.
- The live app currently uses `qwen/qwen3.8-27b` because of Groq's daily free-tier limit on the 120b model, so its LLM behaviour may differ from the saved benchmark.

Each run saves `results/summary.txt`, `results/summary.json` (provider, model, date) and `results/raw_llm_calls.json` (every prompt and reply), so you can rerun and compare. The script paces requests and retries on Groq `429` errors.

## Limitations

- The pilot and benchmark are small.
- The databases do not cover every journal.
- Relevance is judged from the abstract only, and LLM judgements can be wrong.
- Citation metadata is compared in English only.
- Free LLM tiers have rate limits, and model availability changes.

## Project layout

| File | Purpose |
| :--- | :--- |
| `app.py` | Web interface |
| `verifier.py` | Core checking logic |
| `llm.py` | LLM wrapper |
| `ui_extras.py` | Extra tabs |
| `ui_extras_2.py` | PDF report generator |
| `evaluate.py` | Evaluation script |
| `benchmark_data.py` | Labelled citations |
| `test_offline.py` | Offline tests |
| `requirements.txt` | Dependencies |

## License

MIT (see [`LICENSE`](LICENSE)).
