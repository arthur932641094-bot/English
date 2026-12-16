# Arthur's English Notebook

A personal English vocabulary notebook in a single static page, `index.html`. It holds words, phrasal verbs, phrases, sentences, grammar, Aussie slang and word clusters. Each card gives a Chinese feel for the word, a plain-English core meaning, and real examples.

Open `index.html` in a browser, or serve the repo with GitHub Pages. It has no build step and no dependencies.

## Using the page

- **Search** matches every word you type, in any order, across headwords, Chinese, examples and notes. Curly and straight apostrophes are treated as the same. A date such as `2026-12-08` finds the cards added or updated that day. Press `Esc` to clear the search.
- **Category chips** filter to one section. The number on each chip is how many cards match the current search.
- **Level** (等级) filters the topic sections (Spatial Vocabulary, RE- Vocabulary Family and Electrical & Electronics) by level: 1 日常高频, 2 职场 / 工程高频, 3 进阶, 4 专业词汇 (RE and EE). Choosing a level hides cards that have no level.
- **Sort** switches between browsing by category and one list by date. "Newest first" orders cards by their last real change, so a card that was just expanded comes up with the new ones; its date tag reads `2026-11-25 · 更新 2026-12-08`. "Oldest first" uses the date added.
- **另见 links**: card names in "另见 … 卡 / cluster" notes are clickable and jump to that card.
- **The URL keeps state.** `#q=hold%20back&f=chunk&s=new` reopens a search, filter and sort; `#c-tweezers` opens one card. Both are shareable.
- **Theme button** cycles Auto → Light → Dark. The choice is remembered in this browser.

## File layout

```
index.html
  <head>        meta, favicon, theme bootstrap, all CSS
  header.cover  title, entry count, last-updated date (both filled in by the script)
  nav.filter    search, category chips, sort select, result count, theme button
  section#chunks    data-sec="chunk"
  section#words     data-sec="word"
  section#phrases   data-sec="phrase"
  section#sentences data-sec="sentence"
  section#grammar   data-sec="grammar"
  section#slang     data-sec="slang"
  section#clusters  data-sec="cluster"
  section#spatial   data-sec="spatial" data-order="fixed"   Spatial Vocabulary, 14 sub-topics div.sub#sp-01 … #sp-14
  section#re        data-sec="re" data-order="fixed"        RE- Vocabulary Family, 10 sub-topics div.sub#re-01 … #re-10
  section#ee        data-sec="ee" data-order="fixed"        Electrical & Electronics, 13 sub-topics div.sub#ee-01 … #ee-13
  <script>      search, filters, sort, 另见 links, URL state, theme
tools/lib.py    helpers for adding / editing cards
tools/check.py  integrity check (also runs on GitHub on every push)
```

### A card

```html
<article class="card" data-cat="word" data-added="2026-12-08" data-updated="2026-12-08T15:21">
  <div class="card-h"><h3 class="hw">tweezers <span class="ph">/ˈtwiːzəz/ n.</span></h3><span class="badge b-word">word</span></div>
  <p class="zh">镊子</p>
  <p class="core">A small two-pronged tool for picking up tiny things.</p>
  <ul class="ex">
    <li>Grab the <b class="t">tweezers</b> and pull the splinter out. <span class="cjk">拿镊子把刺夹出来。</span></li>
  </ul>
  <p class="note">另见 splinter 卡。</p>
</article>
```

Rules the page relies on:

- `data-cat` must match the section the card sits in. `data-added` is `YYYY-MM-DD`, the day the card was added, and never changes.
- `data-updated` (`YYYY-MM-DDTHH:MM`, UTC) is the last time the card got new content. `card()`, `cluster()` and `edit_card()` set it; `see()` and `edit_card(..., touched=False)` leave it alone, because a cross-reference or a typo fix isn't new content. Cards untouched since the first import don't have it.
- Headwords are unique. A cross-reference is written as `另见 <headword> 卡` (or `cluster`). Several targets are separated by `、`. The name must match the start of the target's headword up to a ` · `, ` / ` or `(`.
- Clusters use `<div class="map">` with `<div class="mg"><h4>…</h4><div class="row"><b>en</b><span>中文</span></div>…</div>` instead of `<ul class="ex">`.
- New cards go at the **top** of their section. The page shows each section newest-first anyway.

### Spatial Vocabulary cards

The Spatial section keeps its own order: topics 1–14, and a hand-made order inside each topic. Each card also has `data-level` (1 日常高频, 2 工程高频, 3 进阶专业) and `data-topic` (1–14). It shows a level tag, and engineering examples start with 🔧. `check.py` requires both attributes and at least one 🔧 example. Each topic heading has a 本专题相关的已有词条 line linking to older cards that cover the same ground, so those words are not duplicated.

```python
html = insert_topic(html, 6, spatial_card(
    "oblique", "/əˈbliːk/", "adj.", "3", 6, "斜的、倾斜的", "Sloping at an angle that is not 90°.",
    [("He made an {oblique} reference to it.", "他拐弯抹角地提了一下。")],
    [("The {oblique} view shows the bracket from above.", "斜视图从上方展示支架。")],
    note="<b>搭配</b>：oblique angle · oblique view。另见 diagonal 卡。"))
```

### RE- Vocabulary Family cards

The RE section works like Spatial: a fixed order, topics 1–10 (`#re-01` … `#re-10`), and a 本组已有词条 line under each topic heading that links to older cards instead of duplicating them. Levels are 1 日常高频, 2 职场高频, 3 进阶词汇, 4 专业词汇. Each word card has IPA, part of speech, a Chinese and an English definition, collocations, examples, and notes on 词形 / 用法 / 辨析. Topic 10 holds the Semantic Comparison cards: one block per word with its core meaning, where it is used and an example. `check.py` requires `data-level` (1–4) and `data-topic` (1–10). No 🔧 example is required.

```python
html = insert_topic(html, 2, re_card(
    "retain", "/rɪˈteɪn/", "v.", "2", 2, "保留、留住", "To keep something rather than lose it.",
    [("The wall {retains} the soil.", "挡土墙挡住土。")],
    note="<b>词形</b>：retention n.。另见 retention 卡。"), prefix="re")
html = insert_topic(html, 10, compare_card("reserve / preserve / conserve", "2", "…", "…",
    [("reserve", "keep for later", "bookings, budgets", "{Reserve} a table.")], [], "…"), prefix="re")
```

### Electrical & Electronics cards

The EE section has 13 sub-topics (`#ee-01` … `#ee-13`), from electrical fundamentals to engineering adjectives. Each sub-topic starts with an "EE 词表" card (`ee_cluster()`) that lists every term in the group with its Chinese, and its note ends with "本组单词卡：另见 … 卡" naming the full word cards (`ee_card()`) in that group. Word cards use the RE levels (2 职场高频, 3 进阶词汇, 4 专业词汇) and `data-topic` 1–13, and have at least one 🔧 example. `check.py` requires `data-level` (1–4) and `data-topic` (1–13) on every EE card.

```python
html = insert_topic(html, 9, ee_card(
    "busbar", "/ˈbʌsbɑː/", "n.", "3", 9, "母排", "A thick copper or aluminium strip that carries large currents.",
    [("🔧 Torque the {busbar} bolts to spec.", "按规定扭矩拧紧母排螺栓。"), ("Each breaker clips onto the {busbar}.", "每个断路器都卡在母排上。")],
    note="另见 EE 词表 · 工业电气 · Industrial electrical cluster。"), prefix="ee")
```

## Adding cards

```python
import sys; sys.path.insert(0, "tools")
from lib import *

html = load()
html = insert_top(html, "words", card(
    "word", 'tweezers <span class="ph">/ˈtwiːzəz/ n.</span>', "镊子",
    "A small two-pronged tool for picking up tiny things.",
    [f"Grab the {T('tweezers')} and pull the splinter out." + cjk("拿镊子把刺夹出来。")],
    note="另见 splinter 卡。"))
html = see(html, "splinter", "tweezers 卡")      # add the link back
save(html)
```

Then check and commit:

```
python3 tools/check.py && git add index.html && git commit -m "Add tweezers"
```

`check.py` fails on unbalanced tags, duplicate headwords, missing or malformed dates, badge/category mismatches, or a card in the wrong section. It lists any `另见` name that doesn't match a card as a warning.
