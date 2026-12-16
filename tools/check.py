#!/usr/bin/env python3
"""Integrity check for index.html. Exits 1 if anything structural is wrong.

    python3 tools/check.py           # errors fail, unresolved 另见 refs are listed as warnings
    python3 tools/check.py --quiet   # only the summary line and errors
    python3 tools/check.py other.html  # check another copy of the page
"""
import html as htmllib
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import PATH, SECTIONS, load  # noqa: E402

quiet = "--quiet" in sys.argv
paths = [a for a in sys.argv[1:] if not a.startswith("--")]
src = load(paths[0] if paths else PATH)
errors, warnings = [], []


def err(msg):
    errors.append(msg)


# ---------- balanced tags ----------
for name, opened, closed in [
    ("article", src.count("<article"), src.count("</article>")),
    ("div", src.count("<div"), src.count("</div>")),
    ("p", len(re.findall(r"<p[ >]", src)), src.count("</p>")),
    ("ul", src.count("<ul"), src.count("</ul>")),
    ("li", src.count("<li>"), src.count("</li>")),
    ("section", src.count("<section"), src.count("</section>")),
]:
    if opened != closed:
        err(f"unbalanced <{name}>: {opened} opened, {closed} closed")

# ---------- cards ----------
cards = list(re.finditer(r'<article class="card"([^>]*)>(.*?)</article>', src, re.S))
heads = []
for m in cards:
    attrs, body = m.group(1), m.group(2)
    hm = re.search(r'<h3 class="hw">(.*?)</h3>', body, re.S)
    line = src.count("\n", 0, m.start()) + 1
    if not hm:
        err(f"line {line}: card without a headword")
        continue
    hw_html = hm.group(1)
    hw = htmllib.unescape(re.sub(r"<[^>]+>", "", re.sub(r'<span class="ph">.*?</span>', "", hw_html))).strip()
    heads.append((hw, re.match(r"[^<]*", hw_html).group(0), line))
    cat = re.search(r'data-cat="([^"]*)"', attrs)
    added = re.search(r'data-added="([^"]*)"', attrs)
    if not cat or cat.group(1) not in SECTIONS.values():
        err(f"line {line}: {hw!r} has a missing or unknown data-cat")
    if not added:
        err(f"line {line}: {hw!r} has no data-added date")
    elif not re.fullmatch(r"\d{4}-\d{2}-\d{2}", added.group(1)):
        err(f"line {line}: {hw!r} has a malformed date {added.group(1)!r}")
    # topic sections: spatial (levels 1-3, topics 1-14, needs a 🔧 example), re (levels 1-4, topics 1-10), ee (levels 1-4, topics 1-13)
    rules = {"spatial": ("123", 14, True), "re": ("1234", 10, False), "ee": ("1234", 13, False)}
    if cat and cat.group(1) in rules:
        levels, ntopics, need_eng = rules[cat.group(1)]
        lv = re.search(r'data-level="([^"]*)"', attrs)
        tp = re.search(r'data-topic="([^"]*)"', attrs)
        if not lv or lv.group(1) not in levels:
            err(f"line {line}: {hw!r} {cat.group(1)} card needs data-level in {'/'.join(levels)}")
        if not tp or not tp.group(1).isdigit() or not 1 <= int(tp.group(1)) <= ntopics:
            err(f"line {line}: {hw!r} {cat.group(1)} card needs data-topic 1-{ntopics}")
        if need_eng and '<ul class="ex">' in body and "🔧" not in body:
            err(f"line {line}: {hw!r} spatial card has no engineering (🔧) example")
    upd = re.search(r'data-updated="([^"]*)"', attrs)
    if upd:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}", upd.group(1)):
            err(f"line {line}: {hw!r} has a malformed data-updated {upd.group(1)!r}")
        elif added and upd.group(1)[:10] < added.group(1):
            err(f"line {line}: {hw!r} data-updated is earlier than data-added")
    badge = re.search(r'<span class="badge b-([a-z]+)">', body)
    if cat and badge and badge.group(1) != cat.group(1):
        err(f"line {line}: {hw!r} badge b-{badge.group(1)} does not match data-cat {cat.group(1)}")

dups = {k: v for k, v in Counter(h[1] for h in heads).items() if v > 1}
for k, v in dups.items():
    err(f"duplicate headword {k!r} ({v} cards)")

# ---------- every card sits in the section for its category ----------
for sm in re.finditer(r'<section id="([^"]+)" data-sec="([^"]+)">(.*?)</section>', src, re.S):
    sid, sec, body = sm.groups()
    if SECTIONS.get(sid) != sec:
        err(f"section #{sid} has data-sec={sec!r}, expected {SECTIONS.get(sid)!r}")
    for cm in re.finditer(r'<article class="card" data-cat="([^"]+)"[^>]*>\s*<div class="card-h"><h3 class="hw">([^<]*)', body):
        if cm.group(1) != sec:
            err(f"{cm.group(2).strip()!r} is data-cat={cm.group(1)} but sits in section #{sid}")

# ---------- 另见 cross-references (same rules as the page script, warnings only) ----------
def norm(s):
    s = s.lower().replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", s)


def key_of(s):
    s = re.sub(r"\s*·\s*", " · ", norm(s).replace("\U0001F1E6\U0001F1FA", "")).strip()
    s = re.sub(r"\s*(卡|cluster)$", "", s)
    s = re.sub(r"[.!?。]+$", "", s)
    return re.sub(r"^[\"']+|[\"']+$", "", s).strip()


keys = {}
for hw, _, _ in heads:
    keys.setdefault(key_of(hw), hw)


def resolves(name):
    k = key_of(name)
    if len(k) < 2:
        return True  # nothing to link
    if k in keys:
        return True
    if any(key.startswith(k) and re.match(r"\s*[·/(（+]", key[len(k):]) for key in keys):
        return True
    if sum(1 for key in keys if key.endswith(k) and re.search(r"[·/]\s*$", key[:len(key) - len(k)])) == 1:
        return True
    return len(k) >= 5 and sum(1 for key in keys if key.startswith(k + " ")) == 1


text = htmllib.unescape(re.sub(r"<[^>]+>", "", src))
for m in re.finditer(r"另见\s*([^。；（）]+?)\s*(?:句子)?(?:卡|cluster)", text):
    name = m.group(1).strip()
    if name in ("该", "各", "这张", "那张", "句子"):
        continue
    if resolves(name):
        continue
    # split on 、/， first; split a part on commas only if it does not resolve whole
    if all(resolves(p) or all(resolves(q) for q in p.split(",") if q.strip())
           for p in re.split(r"[、，]", name) if p.strip()):
        continue
    warnings.append(f"另见 target not found: {name!r}")

# ---------- report ----------
print(f"cards: {len(heads)} | errors: {len(errors)} | unresolved 另见: {len(warnings)}")
for e in errors:
    print("ERROR", e)
if not quiet:
    for w in warnings:
        print("warn ", w)
sys.exit(1 if errors else 0)
