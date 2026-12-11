"""Build a scene map page from a scene state file.

    python3 build.py scene.json out.html [--portraits DIR] [--party party.json] [--journal journal.json]

Defaults: portraits/, party.json, party-state.json and journal.json next to scene.json or one folder up (each is optional
except portraits). Every token needs a picture: <portraits>/<img>.jpg, any size. The map cuts the
face crops from it, using <portraits>/faces.json when the face isn't near the top middle.
Needs Pillow (pip install pillow). Publish out.html as an Artifact.
"""
import argparse, base64, io, json, os, sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))

ap = argparse.ArgumentParser()
ap.add_argument('state'); ap.add_argument('out')
ap.add_argument('--portraits'); ap.add_argument('--party'); ap.add_argument('--journal')
ap.add_argument('--template', default=os.path.join(HERE, 'template.html'))
a = ap.parse_args()

here = os.path.dirname(os.path.abspath(a.state))
def find(name):  # next to the scene file, or one folder up (scenes/ inside the campaign folder)
    for d in (here, os.path.dirname(here)):
        if os.path.exists(os.path.join(d, name)):
            return os.path.join(d, name)
    return os.path.join(here, name)
lib = a.portraits or find('portraits')
def load(path, name):
    path = path or find(name)
    return json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}

st = json.load(open(a.state, encoding='utf-8'))
party, journal = load(a.party, 'party.json'), load(a.journal, 'journal.json')

# Move & sprint reach: a token without "speed" takes it from party-state.json (party / companions), else the map assumes 30 ft.
_ps = load(None, 'party-state.json')
for t in st['tokens']:
    for sec in ('party', 'companions'):
        src = (_ps.get(sec) or {}).get(t['id'])
        if isinstance(src, dict):
            for k in ('speed', 'fly', 'climb', 'swim'):
                if k in src and k not in t: t[k] = src[k]

# One token per creature: no group tokens. Refuse while any token still has "count" > 1.
_groups = [f"{t['id']} (x{t['count']})" for t in st['tokens'] if (t.get('count') or 1) > 1]
if _groups:
    sys.exit('Group tokens are not allowed: every creature gets its own token in its own square.\n  ' + '\n  '.join(_groups) +
             '\nRun: python3 split_groups.py <state.json>, then check where it put each member.')

# Levels: a cellar, upper floor or roof is its own level (a tab above the map, its own grid and square names).
# The top-level "map" is the main level (id "main", named by "level_name"); "levels" lists the others.
_lv, _errs = {'main': st}, []
for l in st.get('levels') or []:
    if not l.get('id') or l['id'] in _lv: _errs.append(f"level id {l.get('id')!r} missing or used twice ('main' is the top-level map)"); continue
    _lv[l['id']] = l
    if not l.get('name'): _errs.append(f"level {l['id']}: needs a name (the tab label)")
    for k, v in (l.get('terrain') or {}).items():
        if k == ' ' or (k in st['terrain'] and st['terrain'][k] != v):
            _errs.append(f"level {l['id']}: terrain key {k!r} already means something else on another level: pick another letter")
_T = dict(st['terrain']); [_T.update(l.get('terrain') or {}) for l in st.get('levels') or []]
for i, l in _lv.items():
    m = l.get('map') or []
    if not m or len({len(r) for r in m}) != 1: _errs.append(f"level {i}: map rows must all be the same width"); continue
    bad = {c for r in m for c in r} - set(_T) - {' '}
    if bad: _errs.append(f"level {i}: no terrain for {sorted(bad)}")
    for k in l.get('links') or []:
        if k.get('to') not in _lv or k['to'] == i: _errs.append(f"level {i}: link at ({k.get('x')}, {k.get('y')}) goes to unknown level {k.get('to')!r}")
for t in st['tokens']:
    lv = t.get('level', 'main')
    if lv not in _lv: _errs.append(f"token {t['id']}: unknown level {lv!r}")
    elif 'x' in t:
        m = _lv[lv]['map']
        if not (0 <= t['x'] < len(m[0]) and 0 <= t['y'] < len(m)): _errs.append(f"token {t['id']}: ({t['x']}, {t['y']}) is off the {lv} grid")
if _errs: sys.exit('Map problems:\n  ' + '\n  '.join(_errs))

# Nobody living is ever hidden: warn when two living tokens share a square (fine for an owl on a shoulder: "share_ok": true).
# A down token counts as dead with "dead": true, or "dead/slain/killed/corpse" in its note, conds or health; otherwise it is
# asleep or unconscious, drawn as a normal living token, and still fills its space for move reach.
import re
def _dead(t):
    return bool(t.get('down')) and (t.get('dead') is True or (t.get('dead') is not False and bool(re.search(r'\b(dead|slain|killed|corpse)\b',
        ' '.join([str(t.get('note') or '')] + [str(c) for c in t.get('conds') or []] + [str(t.get('health') or '')]), re.I))))
def _squares(t):
    n = t.get('size', 1); return {(t['x'] + i, t['y'] + j) for i in range(n) for j in range(n)}
def _sq(x, y): return (chr(64 + x // 26) if x >= 26 else '') + chr(65 + x % 26) + str(y + 1)
_live = [t for t in st['tokens'] if not _dead(t) and 'x' in t]
for i, p in enumerate(_live):
    for q in _live[i + 1:]:
        both = _squares(p) & _squares(q) if p.get('level', 'main') == q.get('level', 'main') else set()
        if both and not (p.get('share_ok') or q.get('share_ok')):
            print(f"WARNING: {p['id']} and {q['id']} (both living) share {', '.join(_sq(*b) for b in sorted(both))}; "
                  'check the positions, or set "share_ok": true on one if they really share it.', file=sys.stderr)
for t in st['tokens']:
    if t.get('down') and 'x' in t:
        print(f"note: {t['id']} (down) counts as {'DEAD' if _dead(t) else 'ASLEEP/UNCONSCIOUS'}; set \"dead\": true/false if that is wrong", file=sys.stderr)

missing = [f"{t['id']} ({t.get('name', '')}): img {t.get('img')!r}" for t in st['tokens']
           if not (t.get('img') and os.path.exists(os.path.join(lib, t['img'] + '.jpg')))]
if missing:
    sys.exit('No portrait for:\n  ' + '\n  '.join(missing) +
             f'\nAdd <img>.jpg to {lib}. Every token needs a picture.')

faces = load(os.path.join(lib, 'faces.json'), 'faces.json')

def frame(k, im):
    """Face centre (x, y) and w, the width of a head-and-shoulders crop, in source pixels."""
    W, H = im.size
    f = faces.get(k, {})
    return f.get('x', W / 2), f.get('y', H / 3), f.get('w', min(W, H) * 0.8)

def crop(im, cx, cy, side, px):
    """Square crop of `side` px centred on (cx, cy), kept inside the picture; JPEG data URL px x px."""
    W, H = im.size
    side = min(side, W, H)
    left = min(max(cx - side / 2, 0), W - side)
    top = min(max(cy - side / 2, 0), H - side)
    out = im.crop((round(left), round(top), round(left + side), round(top + side))).resize((px, px), Image.LANCZOS)
    buf = io.BytesIO(); out.save(buf, 'JPEG', quality=86)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()

jpeople = {p for sec in ('main', 'side', 'loose', 'done') for e in journal.get(sec, []) for p in e.get('people', [])}
face, port = {}, {}
for k in {t['img'] for t in st['tokens']} | jpeople:
    src = os.path.join(lib, k + '.jpg')
    if not os.path.exists(src):
        continue
    im = Image.open(src).convert('RGB')
    x, y, w = frame(k, im)
    face[k] = crop(im, x, y + 0.128 * w, 0.72 * w, 150)   # map token: close face
    port[k] = crop(im, x, y + 0.154 * w, w, 280)          # top cards: head and shoulders

# Full picture: tapping the round portrait in a character's panel shows the whole, uncropped figure.
full = {}
for k in {t['img'] for t in st['tokens']}:
    im = Image.open(os.path.join(lib, k + '.jpg')).convert('RGB')
    im.thumbnail((1000, 1000), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, 'JPEG', quality=80)
    full[k] = 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()

h = open(a.template, encoding='utf-8').read()
for fn, what in (('const isDead', 'move-reach creature rules'), ('function layers()', 'token layering'), ('function drawTabs()', 'level tabs')):
    assert fn in h, f'template.html lost the {what}: restore it before building'
for key, val in (('__STATE__', st), ('__FACE__', face), ('__PORT__', port), ('__FULL__', full), ('__PARTY__', party),
                 ('__JOURNAL__', journal), ('__SCENE__', '')):
    h = h.replace(key, json.dumps(val, ensure_ascii=False))
h = h.replace('__TITLE__', st['title'])
open(a.out, 'w', encoding='utf-8').write(h)
print('wrote', a.out)
