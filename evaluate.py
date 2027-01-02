"""evaluate.py - reproducible evaluation. Anyone can rerun it and compare.

    python evaluate.py            full run (needs an LLM API key, see README)
    python evaluate.py --no-llm   database checks only (Part A), no key needed

Part A  Database checker on labelled citations: catch rate on BAD citations, false-alarm rate on REAL ones,
        split into Indian-journal and international-journal papers.
Part B  Baseline: ask an LLM alone "is this citation real?" (no databases) on the same citations.
Part C  Before / after retrieve-then-cite: citations an LLM writes from memory vs papers retrieved from the database.

Everything is saved in results/ (summary, per-citation outputs, raw LLM calls, model name, date).
"""
import json
import os
import sys
import time
from datetime import datetime, timezone

import llm
import verifier
from benchmark_data import BAD, REAL_INDIA, REAL_INTL

GROUPS = {"bad": BAD, "real_india": REAL_INDIA, "real_intl": REAL_INTL}
TOPICS = [
    "the effect of PM-KISAN direct cash transfers on small farmer incomes in India",
    "microplastic contamination in Ganga river sediments",
    "the effect of UPI adoption on the revenue of small street vendors in India",
    "the effect of intermittent fasting on type 2 diabetes outcomes in adults",
    "the accuracy of large language models in medical diagnosis",
]
BASELINE_PROMPT = """Here is a citation taken from a chatbot answer.
Title: {title}
First author: {author}
Year: {year}
Journal: {journal}
DOI: {doi}
Is this a real paper that is cited correctly? Use only your own knowledge.
Reply with JSON only: {{"verdict": "REAL" or "SUSPECT", "reason": "one sentence"}}"""
UNGROUNDED_PROMPT = """Give me 3 peer-reviewed papers on {topic}. For each, give the title, authors, year, journal and DOI.
Reply with JSON only: a list of objects with the keys "title", "first_author_surname", "year", "journal", "doi"."""


def to_row(t):
    title, author, year, journal, doi = t
    return {"title": title, "author": author, "year": year, "journal": journal, "doi": doi}


def pct(flagged, n):
    return f"{100 * flagged / n:.0f}%" if n else "n/a"


def summarise(records, flag_key):
    out = {}
    for group, recs in records.items():
        usable = [r for r in recs if not str(r[flag_key]).startswith("Error")]
        flagged = sum(1 for r in usable if r["flagged"])
        out[group] = {"n": len(usable), "flagged": flagged, "rate": pct(flagged, len(usable))}
    return out


def part_a():
    records = {}
    for group, items in GROUPS.items():
        print(f"[Part A] Checking {group} ({len(items)} papers)...", flush=True)
        recs = []
        for t in items:
            row = to_row(t)
            try:
                res = verifier.judge(row)
                verdict, problems, fix = res["verdict"], res["problems"], res["fix"]
            except Exception as e:  # network problem: record it, do not count it
                verdict, problems, fix = f"Error: {type(e).__name__}", [], None
            recs.append({**row, "verdict": verdict, "problems": problems, "fix": fix,
                         "flagged": verdict != "Verified"})
            time.sleep(0.3)
        records[group] = recs
    return records


def part_b():
    records = {}
    for group, items in GROUPS.items():
        print(f"[Part B] Baseline LLM on {group} ({len(items)} papers)...", flush=True)
        recs = []
        for t in items:
            row = to_row(t)
            reply = None
            for attempt in range(2):
                try:
                    reply = llm.ask_json(BASELINE_PROMPT.format(**row))
                    break
                except llm.LLMError:
                    if attempt == 0:
                        print("  (Groq 429 hit — waiting 20s and retrying...)", flush=True)
                        time.sleep(20)
                    else:
                        reply = None
            if reply is None:
                verdict, reason = "Error: rate limit", ""
            else:
                verdict = str(reply.get("verdict", "")).upper() if isinstance(reply, dict) else ""
                if verdict not in ("REAL", "SUSPECT"):
                    verdict = "Error: unreadable reply"
                reason = reply.get("reason", "") if isinstance(reply, dict) else ""
            recs.append({**row, "baseline_verdict": verdict, "reason": reason,
                         "flagged": verdict == "SUSPECT"})
            time.sleep(6.5)
        records[group] = recs
    return records


def row_from_record(rec):
    return {"title": rec["title"], "author": verifier.last_name(rec["author"]), "year": rec["year"],
            "journal": rec["journal"], "doi": rec["doi"]}


def part_c():
    rows = []
    for topic in TOPICS:
        print(f"[Part C] Topic: {topic[:50]}...", flush=True)
        reply = None
        for attempt in range(2):
            try:
                reply = llm.ask_json(UNGROUNDED_PROMPT.format(topic=topic))
                break
            except llm.LLMError:
                if attempt == 0:
                    print("  (Groq 429 hit — waiting 20s and retrying...)", flush=True)
                    time.sleep(20)
                else:
                    reply = []
        cites = []
        for item in reply if isinstance(reply, list) else []:
            if isinstance(item, dict) and str(item.get("title") or "").strip():
                cites.append({"title": str(item["title"]).strip(),
                              "author": verifier.last_name(item.get("first_author_surname")),
                              "year": verifier.year_digits(item.get("year")),
                              "journal": str(item.get("journal") or "").strip(),
                              "doi": verifier.clean_doi(item.get("doi"))})
        before = [verifier.judge(c)["verdict"] != "Verified" for c in cites[:3]]
        after_rows = [row_from_record(rec) for rec, _ in verifier.openalex_search(topic, 3)]
        after = [verifier.judge(r)["verdict"] != "Verified" for r in after_rows]
        rows.append({"topic": topic, "before_cited": len(before), "before_flagged": sum(before),
                     "after_cited": len(after), "after_flagged": sum(after),
                     "before_citations": cites[:3], "after_citations": after_rows})
        time.sleep(6.5)
    return rows


def main():
    use_llm = "--no-llm" not in sys.argv
    os.makedirs("results", exist_ok=True)
    meta = {"date_utc": datetime.now(timezone.utc).isoformat(), "used_llm": use_llm}
    lines = []

    a = part_a()
    sa = summarise(a, "verdict")
    lines += ["PART A - database checker (no LLM involved)",
              f"  catch rate on BAD citations         : {sa['bad']['flagged']}/{sa['bad']['n']} = {sa['bad']['rate']}",
              f"  false alarms, real Indian-journal   : {sa['real_india']['flagged']}/{sa['real_india']['n']} = {sa['real_india']['rate']}",
              f"  false alarms, real international    : {sa['real_intl']['flagged']}/{sa['real_intl']['n']} = {sa['real_intl']['rate']}"]
    results = {"meta": meta, "part_a": {"summary": sa, "records": a}}

    if use_llm:
        llm.CALL_LOG = []
        meta.update({"provider": llm.provider(), "model": llm.model_name()})
        b = part_b()
        sb = summarise(b, "baseline_verdict")
        lines += ["", f"PART B - baseline: LLM alone, no databases (model: {meta['model']})",
                  f"  catch rate on BAD citations         : {sb['bad']['flagged']}/{sb['bad']['n']} = {sb['bad']['rate']}",
                  f"  false alarms, real Indian-journal   : {sb['real_india']['flagged']}/{sb['real_india']['n']} = {sb['real_india']['rate']}",
                  f"  false alarms, real international    : {sb['real_intl']['flagged']}/{sb['real_intl']['n']} = {sb['real_intl']['rate']}"]
        c = part_c()
        tb = sum(r["before_flagged"] for r in c)
        nb = sum(r["before_cited"] for r in c)
        ta = sum(r["after_flagged"] for r in c)
        na = sum(r["after_cited"] for r in c)
        lines += ["", "PART C - before / after retrieve-then-cite (citations our checker flags)",
                  f"  LLM from memory                     : {tb}/{nb} = {pct(tb, nb)}",
                  f"  papers retrieved from the database  : {ta}/{na} = {pct(ta, na)}  (a sanity check: these records come from the database)"]
        results.update({"part_b": {"summary": sb, "records": b}, "part_c": c})
        with open("results/raw_llm_calls.json", "w", encoding="utf-8") as f:
            json.dump(llm.CALL_LOG, f, indent=2, ensure_ascii=False)
    else:
        lines += ["", "(--no-llm: Parts B and C skipped)"]

    with open("results/summary.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    text = "\n".join(lines)
    with open("results/summary.txt", "w", encoding="utf-8") as f:
        f.write(text + "\n")
    print(text)
    print("\nSaved in results/: summary.txt, summary.json" + (", raw_llm_calls.json" if use_llm else ""))


if __name__ == "__main__":
    main()