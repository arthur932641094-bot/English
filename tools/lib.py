"""Helpers for adding and editing cards in index.html.

Typical batch script (run from anywhere):

    import sys; sys.path.insert(0, "tools")
    from lib import *
    html = load()
    html = insert_top(html, "words", card("word", "tweezers <span class=\\"ph\\">/ˈtwiːzəz/ n.</span>",
                      "镊子", "A small tool for picking up tiny things.",
                      [f"Grab the {T('tweezers')} and pull the splinter out." + cjk("拿镊子把刺夹出来。")]))
    html = edit_card(html, "splinter", add_note=" 另见 tweezers 卡。")
    save(html)

Then run `python3 tools/check.py` before committing.
"""
import datetime
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "index.html")
_now = datetime.datetime.now(datetime.timezone.utc)
D = _now.date().isoformat()                 # data-added: the day a card was added
NOW = _now.strftime("%Y-%m-%dT%H:%M")       # data-updated: last real change (UTC), used by "Newest first"

# section id -> data-cat of the cards that live in it
SECTIONS = {"chunks": "chunk", "words": "word", "phrases": "phrase", "sentences": "sentence",
            "grammar": "grammar", "slang": "slang", "clusters": "cluster", "spatial": "spatial",
            "re": "re", "ee": "ee"}

# Spatial Vocabulary topic: level tags and the 14 sub-topics (id sp-01 … sp-14)
LEVELS = {"1": "日常高频", "2": "工程高频", "3": "进阶专业"}
TOPICS = {
    1: ("基础空间方位", "Basic position"),
    2: ("三维物体结构与表面", "Parts & surfaces of 3D objects"),
    3: ("相对位置与空间关系", "Relative position"),
    4: ("地理方位与指南针方向", "Compass & geographic direction"),
    5: ("包围、环绕、覆盖与嵌入", "Surrounding, covering & embedding"),
    6: ("二维几何关系", "2D geometry"),
    7: ("三维空间与工程方向", "3D space & engineering directions"),
    8: ("移动与运动方向", "Movement & direction of motion"),
    9: ("三维旋转与姿态", "Rotation & attitude"),
    10: ("凸起、凹陷及表面形态", "Raised, recessed & surface features"),
    11: ("安装位置与物体朝向", "Mounting position & orientation"),
    12: ("空间排列与分布", "Arrangement & distribution"),
    13: ("管道、容器与流体方向", "Pipes, vessels & flow direction"),
    14: ("工程图纸与观察视角", "Drawings & viewpoints"),
}


def load(path=PATH):
    with open(path, encoding="utf-8") as f:
        return f.read()


def save(html, path=PATH):
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)


# ---------- small markup builders ----------
def T(w):
    """Highlight the target word inside an example."""
    return f'<b class="t">{w}</b>'


def cjk(s):
    """Chinese translation appended to an example."""
    return f' <span class="cjk">{s}</span>'


def row(b, s):
    return f'            <div class="row"><b>{b}</b><span>{s}</span></div>\n'


def mg(h, rows):
    return f'          <div class="mg"><h4>{h}</h4>\n' + "".join(row(*r) for r in rows) + '          </div>\n'


# ---------- whole cards ----------
def card(cat, hw, zh, core, exs, note=None, added=None):
    assert cat in SECTIONS.values(), cat
    lis = "\n".join(f"          <li>{e}</li>" for e in exs)
    n = f'\n        <p class="note">{note}</p>' if note else ""
    return f'''      <article class="card" data-cat="{cat}" data-added="{added or D}" data-updated="{NOW}">
        <div class="card-h"><h3 class="hw">{hw}</h3><span class="badge b-{cat}">{cat}</span></div>
        <p class="zh">{zh}</p>
        <p class="core">{core}</p>
        <ul class="ex">
{lis}
        </ul>{n}
      </article>

'''


def cluster(hw, zh, core, groups, note, added=None):
    """groups = [(heading, [(english, chinese), ...]), ...]"""
    return (f'''      <article class="card" data-cat="cluster" data-added="{added or D}" data-updated="{NOW}">
        <div class="card-h"><h3 class="hw">{hw}</h3><span class="badge b-cluster">cluster</span></div>
        <p class="zh">{zh}</p>
        <p class="core">{core}</p>
        <div class="map">
''' + "".join(mg(h, r) for h, r in groups) + f'''        </div>
        <p class="note">{note}</p>
      </article>

''')


def spatial_card(hw, ipa, pos, level, topic, zh, core, examples, eng_examples, note="", added=None):
    """A card for the Spatial Vocabulary section.

    examples / eng_examples = [(english with {target}, chinese), ...]; engineering ones get a 🔧.
    level is "1" 日常高频, "2" 工程高频 or "3" 进阶专业; topic is 1-14 (see TOPICS).
    """
    assert str(level) in LEVELS and int(topic) in TOPICS and examples and eng_examples, hw
    tgt = lambda s: re.sub(r"\{(.+?)\}", lambda m: T(m.group(1)), s)
    ph = f'{ipa} <i>{pos}</i>' if ipa else f'<i>{pos}</i>'
    lis = [tgt(en) + cjk(zh) for en, zh in examples] + ["🔧 " + tgt(en) + cjk(zh) for en, zh in eng_examples]
    body = "\n".join(f"          <li>{x}</li>" for x in lis)
    n = f'\n        <p class="note">{note}</p>' if note else ""
    return f'''      <article class="card" data-cat="spatial" data-added="{added or D}" data-updated="{NOW}" data-level="{level}" data-topic="{int(topic)}">
        <div class="card-h"><h3 class="hw">{hw} <span class="ph">{ph}</span></h3><span class="badge b-spatial">spatial</span><span class="lvl l{level}">{LEVELS[str(level)]}</span></div>
        <p class="zh">{zh}</p>
        <p class="core">{core}</p>
        <ul class="ex">
{body}
        </ul>{n}
      </article>

'''


# RE- Vocabulary Family topic: four frequency levels and ten sub-topics (id re-01 … re-10)
RE_LEVELS = {"1": "日常高频", "2": "职场高频", "3": "进阶词汇", "4": "专业词汇"}
RE_TOPICS = {
    1: ("返回、恢复、反转", "Return, recover, reverse"),
    2: ("保留、限制、抵抗", "Keep, limit, resist"),
    3: ("拒绝、撤销、放弃、解除", "Reject, cancel, give up, release"),
    4: ("减少、调整、解决、改善", "Reduce, adjust, fix, improve"),
    5: ("表达、交流、认知、信息", "Expressing, communicating, knowing"),
    6: ("情绪、态度、性格、行为", "Feelings, attitude, behaviour"),
    7: ("商务、职场、责任、获取", "Business, work, getting things"),
    8: ("工程与技术词汇", "Engineering & technical"),
    9: ("其他值得掌握的独立词汇", "Other useful words"),
    10: ("易混词对比", "Semantic Comparison"),
}


def re_card(hw, ipa, pos, level, topic, zh, core, examples, note="", added=None):
    """A word card for the RE- Vocabulary Family section.

    examples = [(english with {target}, chinese), ...]; start the English with 🔧 for an engineering example.
    level: "1" 日常高频, "2" 职场高频, "3" 进阶词汇, "4" 专业词汇; topic 1-9 (10 is for compare_card).
    """
    assert str(level) in RE_LEVELS and 1 <= int(topic) <= 9 and len(examples) >= 2, hw
    tgt = lambda s: re.sub(r"\{(.+?)\}", lambda m: T(m.group(1)), s)
    ph = f'{ipa} <i>{pos}</i>' if ipa else f'<i>{pos}</i>'
    body = "\n".join(f"          <li>{tgt(en)}{cjk(zh)}</li>" for en, zh in examples)
    n = f'\n        <p class="note">{note}</p>' if note else ""
    return f'''      <article class="card" data-cat="re" data-added="{added or D}" data-updated="{NOW}" data-level="{level}" data-topic="{int(topic)}">
        <div class="card-h"><h3 class="hw">{hw} <span class="ph">{ph}</span></h3><span class="badge b-re">re-</span><span class="lvl l{level}">{RE_LEVELS[str(level)]}</span></div>
        <p class="zh">{zh}</p>
        <p class="core">{core}</p>
        <ul class="ex">
{body}
        </ul>{n}
      </article>

'''


def compare_card(hw, level, zh, core, words, examples, note, added=None, topic=10):
    """A Semantic Comparison card: one block per word (core meaning / where it is used / example),
    then contrast examples and a note on what cannot be swapped.

    words = [(word, core, used_for, example), ...]; examples = [(english with {target}, chinese), ...]
    """
    assert str(level) in RE_LEVELS and len(words) >= 2 and examples, hw
    tgt = lambda s: re.sub(r"\{(.+?)\}", lambda m: T(m.group(1)), s)
    groups = "".join(mg(w, [("核心", c), ("用在", u), ("例", e)]) for w, c, u, e in words)
    body = "\n".join(f"          <li>{tgt(en)}{cjk(zh)}</li>" for en, zh in examples)
    return f'''      <article class="card" data-cat="re" data-added="{added or D}" data-updated="{NOW}" data-level="{level}" data-topic="{topic}">
        <div class="card-h"><h3 class="hw">{hw}</h3><span class="badge b-re">re- 对比</span><span class="lvl l{level}">{RE_LEVELS[str(level)]}</span></div>
        <p class="zh">{zh}</p>
        <p class="core">{core}</p>
        <div class="map">
{groups}        </div>
        <ul class="ex">
{body}
        </ul>
        <p class="note">{note}</p>
      </article>

'''


# Electrical & Electronics topic: same four levels as RE; 13 sub-topics (id ee-01 … ee-13)
EE_TOPICS = {
    1: ("电学基础", "Electrical fundamentals"),
    2: ("电子元器件", "Electronic components"),
    3: ("电路设计", "Circuit design"),
    4: ("信号与信号处理", "Signals & signal processing"),
    5: ("电力电子", "Power electronics"),
    6: ("PCB 设计与制造", "PCB design & manufacturing"),
    7: ("嵌入式与通信", "Embedded systems & communication"),
    8: ("测量与故障排查", "Measurement & troubleshooting"),
    9: ("工业电气", "Industrial electrical"),
    10: ("传感器与仪表", "Sensors & instrumentation"),
    11: ("阴极保护与腐蚀", "Cathodic protection & corrosion"),
    12: ("工程动词", "Engineering verbs"),
    13: ("工程形容词", "Engineering adjectives"),
}


def ee_card(hw, ipa, pos, level, topic, zh, core, examples, note="", added=None):
    """A word card for the Electrical & Electronics section (levels as RE_LEVELS, topic 1-13).

    examples = [(english with {target}, chinese), ...]; start the English with 🔧 for a site example.
    """
    assert str(level) in RE_LEVELS and int(topic) in EE_TOPICS and len(examples) >= 2, hw
    tgt = lambda s: re.sub(r"\{(.+?)\}", lambda m: T(m.group(1)), s)
    ph = f'{ipa} <i>{pos}</i>' if ipa else f'<i>{pos}</i>'
    body = "\n".join(f"          <li>{tgt(en)}{cjk(zh)}</li>" for en, zh in examples)
    n = f'\n        <p class="note">{note}</p>' if note else ""
    return f'''      <article class="card" data-cat="ee" data-added="{added or D}" data-updated="{NOW}" data-level="{level}" data-topic="{int(topic)}">
        <div class="card-h"><h3 class="hw">{hw} <span class="ph">{ph}</span></h3><span class="badge b-ee">EE</span><span class="lvl l{level}">{RE_LEVELS[str(level)]}</span></div>
        <p class="zh">{zh}</p>
        <p class="core">{core}</p>
        <ul class="ex">
{body}
        </ul>{n}
      </article>

'''


def ee_cluster(hw, topic, zh, core, groups, note, level="2", added=None):
    """A word-list cluster for one Electrical & Electronics sub-topic. groups = [(heading, [(en, zh), ...]), ...]"""
    assert int(topic) in EE_TOPICS, hw
    return (f'''      <article class="card" data-cat="ee" data-added="{added or D}" data-updated="{NOW}" data-level="{level}" data-topic="{int(topic)}">
        <div class="card-h"><h3 class="hw">{hw}</h3><span class="badge b-ee">EE 词表</span><span class="lvl l{level}">{RE_LEVELS[str(level)]}</span></div>
        <p class="zh">{zh}</p>
        <p class="core">{core}</p>
        <div class="map">
''' + "".join(mg(h, r) for h, r in groups) + f'''        </div>
        <p class="note">{note}</p>
      </article>

''')


def insert_topic(html, topic, block, top=False, prefix="sp"):
    """Add a card to a topic sub-grid, e.g. prefix "sp" (Spatial) or "re" (RE family);
    at the end, or at the top with top=True."""
    m = re.search(rf'<div class="sub" id="{prefix}-{int(topic):02d}">.*?<div class="grid">\n\n(.*?)    </div>\n  </div>', html, re.S)
    assert m, topic
    i = m.start(1) if top else m.end(1)
    return html[:i] + block + html[i:]


def insert_top(html, sec_id, block):
    """Insert a card block at the top of a section's grid."""
    assert sec_id in SECTIONS, sec_id
    m = re.search(rf'<section id="{sec_id}" data-sec="[^"]+">.*?<div class="grid">\n\n', html, re.S)
    assert m, sec_id
    return html[:m.end()] + block + html[m.end():]


# ---------- editing existing cards ----------
def find_card(html, hw):
    """Return the regex match for the single card whose headword starts with `hw` exactly."""
    ms = list(re.finditer(r'<article class="card"[^>]*>\s*<div class="card-h"><h3 class="hw">'
                          + re.escape(hw) + r'(?:\s*<span|</h3>).*?</article>', html, re.S))
    assert len(ms) == 1, (hw, len(ms))
    return ms[0]


def touch(blk):
    """Set data-updated on a card block to now, keeping data-added as it is."""
    head = blk[:blk.index('>')]
    if 'data-updated="' in head:
        new = re.sub(r'data-updated="[^"]*"', f'data-updated="{NOW}"', head, count=1)
    else:
        new = head + f' data-updated="{NOW}"'
    return new + blk[len(head):]


def edit_card(html, hw, add_note=None, add_ex=None, tr=None, touched=True):
    """Append to a card's note, add examples, or attach Chinese translations to examples.

    tr = [(exact text that ends an <li>, chinese), ...]
    touched=True marks the card as updated now, so it shows up under "Newest first".
    Pass touched=False for changes that are not new content (cross-references, typo fixes).
    """
    m = find_card(html, hw)
    blk = touch(m.group(0)) if touched else m.group(0)
    for frag, zh in (tr or []):
        k = frag + "</li>"
        assert blk.count(k) == 1, (hw, frag)
        blk = blk.replace(k, frag + cjk(zh) + "</li>")
    if add_ex:
        lis = "".join(f"          <li>{e}</li>\n" for e in add_ex)
        i = blk.rfind('        </ul>')
        assert i >= 0, (hw, 'no <ul> to add examples to')
        blk = blk[:i] + lis + blk[i:]
    if add_note:
        if '<p class="note">' in blk:
            i = blk.rfind('</p>')
            blk = blk[:i] + add_note + blk[i:]
        else:
            i = blk.rfind('      </article>')
            blk = blk[:i] + f'        <p class="note">{add_note}</p>\n' + blk[i:]
    return html[:m.start()] + blk + html[m.end():]


def see(html, hw, txt):
    """Add a cross-reference sentence to a card's note: see(html, "splinter", "tweezers 卡")."""
    return edit_card(html, hw, add_note=" 另见 " + txt + "。", touched=False)
