"""Run once inside the project folder:  python fix.py
Fixes two false alarms: (1) titles stored with a separate subtitle, (2) shortened journal names."""
import shutil

code = open("verifier.py", encoding="utf-8").read()
if "def match(said, rec)" in code:
    raise SystemExit("Already fixed. Nothing changed.")

HELPERS = '''def match(said, rec):
    """Compare with the main title and with 'title: subtitle'; keep the better score."""
    score = title_score(said, rec["title"])
    if rec.get("subtitle"):
        score = max(score, title_score(said, rec["title"] + " " + rec["subtitle"]))
    return score


def abbreviates(a, b):
    """True if one journal name shortens the other word by word, e.g. 'Proc Indian Acad Sci'."""
    skip = {"of", "the", "and", "for", "in"}
    x, y = ([w for w in norm(n).split() if w not in skip] for n in (a, b))
    short, long_ = sorted((x, y), key=len)
    return len(short) >= 3 and all(l.startswith(s) for s, l in zip(short, long_))


def words(s):'''

# (old text, new text, how many times it must appear)
CHANGES = [
    ('"title": clean((item.get("title") or [""])[0]),',
     '"title": clean((item.get("title") or [""])[0]),\n        "subtitle": clean((item.get("subtitle") or [""])[0]),', 1),
    ('def words(s):', HELPERS, 1),
    ('title_score(title, rec["title"])', 'match(title, rec)', 1),
    ('title_score(title, h["title"])', 'match(title, h)', 1),
    ('title_score(row["title"], rec["title"])', 'match(row["title"], rec)', 2),
    ('title_score(row["title"], doi_rec["title"])', 'match(row["title"], doi_rec)', 1),
    ('title_score(rec["title"], check["title"])', 'match(rec["title"], check)', 1),
    ('or a in b or b in a', 'or a in b or b in a or abbreviates(said, official)', 1),
]
for old, new, times in CHANGES:
    if code.count(old) != times:
        raise SystemExit("verifier.py is not as expected. Nothing changed. Missing: " + old)
    code = code.replace(old, new)

shutil.copy("verifier.py", "verifier_backup.py")
open("verifier.py", "w", encoding="utf-8").write(code)
print("Fixed. Old version saved as verifier_backup.py")