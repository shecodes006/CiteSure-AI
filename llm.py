"""llm.py - one small wrapper around free LLM APIs (Groq or Google Gemini).

API keys are read from environment variables and are never stored in code or in the repo:
    GROQ_API_KEY      (default provider)
    GEMINI_API_KEY    (set LLM_PROVIDER=gemini to use Gemini instead)
Optional: LLM_MODEL=<model id> forces a model. Otherwise the best available model is picked
from the provider's live model list, because free-tier model names change often.
"""
import json
import os
import re
import time
from datetime import datetime, timezone

import requests

GROQ_URL = "https://api.groq.com/openai/v1"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta"
GROQ_PREFERRED = ["llama-3.3-70b-versatile", "openai/gpt-oss-120b",
                  "llama-3.1-8b-instant", "openai/gpt-oss-20b"]
GROQ_SKIP = ("whisper", "guard", "tts", "playai", "orpheus", "embed")
GEMINI_SKIP = ("image", "tts", "audio", "live", "embedding", "robotics", "computer-use", "veo", "imagen")

CALL_LOG = None  # evaluate.py sets this to a list to keep raw outputs; the web app never logs anything
_model = None


class LLMError(Exception):
    """Raised with a message a student can understand."""


def provider():
    return os.environ.get("LLM_PROVIDER", "groq").lower()


def _key():
    name = "GROQ_API_KEY" if provider() == "groq" else "GEMINI_API_KEY"
    key = os.environ.get(name)
    if not key:
        raise LLMError(f"No API key found. Set the {name} environment variable (see the README).")
    return key.strip()


def _request(method, url, **kw):
    """HTTP call with short timeout and fast-failing retries on 429/5xx."""
    last = "unknown problem"
    for attempt in range(2):
        try:
            r = requests.request(method, url, timeout=20, **kw)
        except requests.RequestException as e:
            last = f"network problem ({type(e).__name__})"
            if attempt == 0:
                print(f"  [llm] {last} — retrying in 2s...", flush=True)
                time.sleep(2)
                continue
            break
        if r.status_code == 429 or r.status_code >= 500:
            last = f"provider busy (HTTP {r.status_code})"
            if attempt == 0:
                try:
                    wait = min(float(r.headers.get("retry-after", "")), 10)
                except ValueError:
                    wait = 5
                print(f"  [llm] {last} — waiting {wait:.0f}s and retrying...", flush=True)
                time.sleep(wait)
                continue
            break
        if r.status_code in (401, 403):
            raise LLMError("The API key was rejected. Check that it is copied correctly, with no spaces.")
        if r.status_code >= 400:
            raise LLMError(f"The LLM provider returned HTTP {r.status_code}: {r.text[:200]}")
        return r.json()
    raise LLMError(f"The LLM provider is not responding ({last}). "
                   "Wait a minute and try again; free tiers have rate limits.")

def model_name():
    """Choose a model once per run."""
    global _model
    if _model:
        return _model
    forced = os.environ.get("LLM_MODEL")
    if forced:
        _model = forced
        return _model
    if provider() == "groq":
        data = _request("GET", f"{GROQ_URL}/models", headers={"Authorization": f"Bearer {_key()}"})
        ids = [m["id"] for m in data.get("data", [])
               if not any(s in m["id"].lower() for s in GROQ_SKIP)]
        for pref in GROQ_PREFERRED:
            if pref in ids:
                _model = pref
                return _model
        if not ids:
            raise LLMError("No usable chat model is available for this key.")
        _model = ids[0]
    else:
        data = _request("GET", f"{GEMINI_URL}/models", params={"key": _key(), "pageSize": 200})
        names = []
        for m in data.get("models", []):
            n = m.get("name", "").replace("models/", "")
            if ("generateContent" in m.get("supportedGenerationMethods", [])
                    and "flash" in n and not any(s in n for s in GEMINI_SKIP)):
                names.append(n)
        pool = [n for n in names if "preview" not in n and "exp" not in n] or names
        pool = [n for n in pool if "lite" not in n] or pool
        if not pool:
            raise LLMError("No usable Gemini model is available for this key.")
        _model = sorted(pool)[-1]
    return _model


def ask(prompt, temperature=0.0):
    """Send one prompt, return the text of the answer. Temperature 0 for repeatable results."""
    m = model_name()
    if provider() == "groq":
        data = _request("POST", f"{GROQ_URL}/chat/completions",
                        headers={"Authorization": f"Bearer {_key()}"},
                        json={"model": m, "temperature": temperature,
                              "messages": [{"role": "user", "content": prompt}]})
        text = data["choices"][0]["message"].get("content") or ""
    else:
        data = _request("POST", f"{GEMINI_URL}/models/{m}:generateContent", params={"key": _key()},
                        json={"contents": [{"role": "user", "parts": [{"text": prompt}]}],
                              "generationConfig": {"temperature": temperature}})
        cands = data.get("candidates") or []
        if not cands:
            raise LLMError("The model returned no answer (it may have been blocked). Try rephrasing.")
        text = "".join(p.get("text", "") for p in cands[0].get("content", {}).get("parts", []))
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
    if CALL_LOG is not None:
        CALL_LOG.append({"time": datetime.now(timezone.utc).isoformat(), "provider": provider(),
                         "model": m, "temperature": temperature, "prompt": prompt, "response": text})
    return text


def ask_json(prompt):
    """Ask for JSON and parse it. Returns a dict or list, or None if the reply was not valid JSON."""
    text = ask(prompt)
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip(), flags=re.M).strip()
    spots = [(text.find(o), o, c) for o, c in (("{", "}"), ("[", "]")) if text.find(o) != -1]
    for start, _, close in sorted(spots):
        end = text.rfind(close)
        if end > start:
            try:
                return json.loads(text[start:end + 1])
            except json.JSONDecodeError:
                continue
    return None
