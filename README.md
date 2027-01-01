# Break the Machine: an AI citation verifier

GHCI 27 Hackathon, **Problem Statement 3: Break the Machine, Stress-Testing GenAI** (verifier direction).

Chatbots invent or garble references, and students and researchers cite them. This tool takes a chatbot's answer,
finds every citation in it, checks each one against scholarly databases, explains what is wrong in plain language,
offers the correct DOI when it can, and can rewrite the answer using only papers the databases actually returned.

## The problem (pilot, preliminary)

In a small pilot, four chatbots gave 89 citations on medical, economic and Indian topics. 63 were checked against
official records; 10 were wrong or untraceable, and all 10 were confirmed by hand. With web search on, at least 2 of 57
citations were wrong; with search off, at least 8 of 32. These are preliminary pilot figures, not statistical estimates
(the checked sample was chosen by suspicion, so the true rate is unknown). Two patterns stood out:

* **Merged citations**: a title from one real paper attached to the DOI, authors and journal of another.
* **Fake DOIs that open unrelated papers**: for example a Ganga microplastics DOI that opened a study on lead in grass carp.

A "does this DOI exist?" check passes both.

## What it does

| Failure found in the pilot | How the tool catches it |
|---|---|
| Fake DOI that opens an unrelated paper | Database lookup: the DOI's record shares almost no words with the cited title -> **Likely fabricated** |
| Merged citation (title of paper A, DOI of paper B) | Looks up the DOI and the title separately; shows both papers and offers the DOI that matches the title |
| Wrong or non-resolving DOI, wrong first author or journal | Field-by-field comparison with the official record -> **Needs human check**, with a corrected DOI link |
| Real paper cited for something it does not study | An LLM reads the official abstract and judges whether it supports what the student asked |
| Students cannot tell what is wrong | An LLM writes a two-sentence plain-language explanation from the findings |
| Chatbot invents references in the first place | **Retrieve-then-cite**: answer only from papers retrieved from the database |

### Extra tabs (`ui_extras.py`)

* **Check in your language:** the same check, with the explanation written in Hindi or Marathi (labels and database facts stay in English).
* **Stress-test a chatbot:** a live "break the machine" demo. The model names papers from memory with no search, and every citation is checked against the databases, giving a break rate for that topic (one topic, one run: an illustration, not a benchmark).
* **Evidence:** shows the latest saved results from `evaluate.py`.

Database answers are cached within a run, so repeated demo checks are faster and use fewer calls against free-tier limits.

**The rule that keeps it honest:** the databases decide whether a paper exists and supply every DOI. The LLM never decides
existence and never writes a DOI. If the LLM is unsure, or no abstract is available, the tool says so and never guesses.

## Architecture

```
 student's question + chatbot answer
              |
   [LLM]  extract each citation and the claim it supports
              |
   [code] look up DOI / title in Crossref and OpenAlex
          compare title, first author, year, journal, DOI
          -> verdict  +  corrected DOI taken from the database (re-checked)
              |
   [code] fetch the official abstract from OpenAlex
   [LLM]  does the paper support the claim?  + plain-language explanation
              |
   Verified  /  Needs human check  /  Likely fabricated      (every verdict links to its source)

 Fix mode:  question -> OpenAlex search -> [LLM] answers using ONLY the retrieved abstracts, citing [1], [2]
```

## Tech stack

* Python 3, `requests`, Gradio (web interface)
* **Data sources:** Crossref REST API and OpenAlex API (both free, no account needed; an email address is sent politely with each request)
* **GenAI:** a free-tier LLM through Groq (default) or Google Gemini. The model is chosen at run time from the provider's live model list,
  because free-tier model names change often (for example Llama 3.3 70B on Groq when available). Temperature is 0.
  The exact provider and model used for any evaluation are saved in `results/summary.json`.

## GenAI components

1. **Citation extraction**: reads free text in any citation style and returns structured citations plus the claim each supports.
2. **Relevance judge**: reads the official abstract and labels it supports / partly / does_not_address / cannot_tell.
3. **Plain-language explanation**: turns the findings into advice a student can act on, using only those findings.
4. **Retrieve-then-cite**: answers a question using only papers returned by the database.

## Run it

```bash
pip install -r requirements.txt
export CONTACT_EMAIL="you@example.com"        # used when calling the free databases
export GROQ_API_KEY="..."                     # free key from console.groq.com (never commit it)
# or: export LLM_PROVIDER=gemini ; export GEMINI_API_KEY="..."   (free key from aistudio.google.com)

python test_offline.py      # 20 tests, no internet or key needed
python app.py               # opens the web app
python evaluate.py          # reproducible evaluation (needs a key); add --no-llm for database checks only
```

In Google Colab: upload the files, then run `!pip install -q requests gradio`, set the environment variables in a cell
(use Colab "Secrets" for the key), and run `import app; app.demo.launch(share=True)`.

## Evaluation and reproducibility

`evaluate.py` measures, on the labelled citations in `benchmark_data.py`:

* **Part A, database checker:** catch rate on known-bad citations; false-alarm rate on real papers, split into Indian-journal and international-journal papers.
* **Part B, baseline:** the same citations judged by an LLM alone ("is this real?") with no databases.
* **Part C, before/after retrieve-then-cite:** citations an LLM writes from memory vs papers retrieved from the database.

Every run saves `results/summary.txt`, `results/summary.json` (including provider, model and date) and
`results/raw_llm_calls.json` (every prompt and reply), so a judge can rerun it and compare.

### Latest results

TODO: run `python evaluate.py` and paste `results/summary.txt` here, with the date and model name.

Earlier prototype run (database checks only, 10 known-bad and 8 real citations, built around the same citations, so preliminary):
all 10 bad citations flagged, none of the 8 real papers flagged, four corrected DOIs offered.
A small manual test of the relevance judge (6 abstracts, 3 chatbots) matched our reference labels in 11 of 18 runs; every miss was one step off.

## Security, privacy and responsible AI

* **No storage.** The web app does not save or log what users paste. Only the evaluation script writes logs, and only for its own test data.
* **Keys stay out of the code.** API keys are read from environment variables; `.env` is in `.gitignore`.
* **What leaves the machine.** The pasted question and answer and public abstracts are sent to the chosen LLM provider, and public
  citation details to Crossref and OpenAlex. Do not paste personal data. Free tiers can have their own data terms (some providers may use
  free-tier prompts to improve their products), so check your provider's terms.
* **Prompt injection.** Pasted text and abstracts are treated as data. Verdicts and DOIs are produced by code, so injected text cannot
  change them. The worst case is a wrong explanation, which is why every verdict links to its source.
* **No guessing.** Unsure cases and missing abstracts are shown as such. A missing abstract never downgrades a real paper.
* **Fairness.** Real papers from journals missing in the databases appear as "check manually", never "fake", and the evaluation
  measures whether real Indian-journal papers are flagged more often than international ones.
* **Human in the loop.** This is a screening aid, not a final judgement.

## Limitations (honest)

* Pilot sample is small, the checked portion was chosen by suspicion, and the checker was developed on the same citations it was first tested on.
* Crossref and OpenAlex do not cover every journal. Some real papers will be flagged for manual checking.
* Relevance is judged from the abstract only; LLM judgements can be wrong (see the manual test above).
* Free LLM tiers have rate limits; model availability changes.
* Citation metadata is compared in English only.

## Scalability and real-world use

Each check costs a handful of API calls (one to extract citations, one per citation) plus free database lookups, so the cost per
check is very low and the method works for any field the databases cover. Natural users: students and first-generation learners,
early-career researchers, university libraries, and anyone reviewing AI-assisted writing. The same pipeline can be exposed as an API.

## Files

`app.py` web interface · `ui_extras.py` extra tabs (`app_extras.py` runs them on their own) · `verifier.py` core logic · `llm.py` LLM wrapper · `evaluate.py` evaluation ·
`benchmark_data.py` labelled citations · `test_offline.py` tests · `requirements.txt`

## License

MIT (see `LICENSE`).