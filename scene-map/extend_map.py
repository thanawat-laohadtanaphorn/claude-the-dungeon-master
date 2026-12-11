"""Extend a scene map with a new grid section joined to it (Thanawat, Dec 2).
When someone moves off the edge of the grid, draw the area they run into as a section and join it on:

    python3 extend_map.py <scene>-NN.json section.json <scene>-NN+1.json [--level <id>]

On a multi-level map (Dec 10) it extends the top-level map unless --level names another level (e.g. cellar);
only that level's tokens, labels and stair links move.

section.json:
  {"name": "Quill Lane & the back lanes",      # shown as a tag on the map and in the tap info
   "side": "west",                             # west | east | north | south  (or give "dx"/"dy" instead)
   "offset": 0,                                # squares along the shared edge, from the old grid's top / left edge
   "map": ["HHHH...", ...],                    # rows, like any state "map"; ' ' = not mapped
   "terrain": {"c": {...}, ...},               # new terrain keys only (existing keys can be reused as they are)
   "labels": [...], "tokens": [...]}           # optional, in the SECTION's own coordinates

The result is one bigger grid: the old area keeps its tiles, tokens and labels, shifted if the new section
is west or north of it; squares neither section covers are ' ' (dim, can't be entered). Square names are
re-lettered from the new top-left (columns run A..Z, AA, AB...), so after a west/north extension the old
squares get new names: the script prints the shift. state["sections"] keeps each section's box for the
outline and tag; the newest gets a ✦.
"""
import json, sys

def extend(st, sec, level=None):
    """level (Dec 10): the id of the level to extend on a multi-level map; None / "main" = the top-level map."""
    if level and level != 'main':
        L = next((l for l in st.get('levels') or [] if l.get('id') == level), None)
        if not L: sys.exit(f'no level {level!r} in this state')
        T = dict(st['terrain']); [T.update(l.get('terrain') or {}) for l in st.get('levels') or []]
        sub = {'map': L['map'], 'terrain': T, 'sections': L.get('sections'), 'labels': L.get('labels', []), 'title': L['name'], 'area': L.get('area') or L['name'],
               'links': L.get('links', []), 'tokens': [t for t in st['tokens'] if t.get('level') == level]}
        before = set(T)
        for t in sec.get('tokens', []): t['level'] = level
        ox, oy = extend(sub, sec)
        st['tokens'] += [t for t in sub['tokens'] if t not in st['tokens']]
        L['map'], L['sections'], L['labels'] = sub['map'], sub['sections'], sub['labels']
        new = {k: T[k] for k in set(T) - before}
        if new: L.setdefault('terrain', {}).update(new)
        _shift_arrivals(st, level, ox, oy)
        return ox, oy
    M, R, C = st['map'], len(st['map']), len(st['map'][0])
    sm = sec['map']; h, w = len(sm), max(len(r) for r in sm)
    sm = [r.ljust(w) for r in sm]
    side, off = sec.get('side'), sec.get('offset', 0)
    if 'dx' in sec or 'dy' in sec: dx, dy = sec.get('dx', 0), sec.get('dy', 0)
    elif side == 'west': dx, dy = -w, off
    elif side == 'east': dx, dy = C, off
    elif side == 'north': dx, dy = off, -h
    elif side == 'south': dx, dy = off, R
    else: sys.exit('section needs "side" (west/east/north/south) or "dx"/"dy"')
    ox, oy = -min(0, dx), -min(0, dy)                 # how far the old grid shifts
    W, H = max(C, dx + w) + ox, max(R, dy + h) + oy
    g = [[' '] * W for _ in range(H)]
    for y, r in enumerate(M):
        for x, c in enumerate(r): g[y + oy][x + ox] = c
    for y, r in enumerate(sm):
        for x, c in enumerate(r):
            if c == ' ': continue
            if g[y + dy + oy][x + dx + ox] != ' ': sys.exit(f'section overlaps the existing map at column {x + dx}, row {y + dy}')
            g[y + dy + oy][x + dx + ox] = c
    T = st['terrain']
    for k, v in sec.get('terrain', {}).items():
        if k == ' ': sys.exit("' ' is reserved for unmapped squares")
        if k in T and T[k] != v: sys.exit(f'terrain key {k!r} already means {T[k]["name"]!r}: pick another letter')
        T[k] = v
    used = {c for r in g for c in r} - {' '}
    if used - set(T): sys.exit(f'no terrain for: {sorted(used - set(T))}')
    secs = st.get('sections') or [{'name': st.get('area') or st['title'].split(':')[0].strip(), 'x': 0, 'y': 0, 'w': C, 'h': R}]
    for s in secs: s['x'] += ox; s['y'] += oy; s.pop('new', None)
    secs.append({'name': sec['name'], 'x': dx + ox, 'y': dy + oy, 'w': w, 'h': h, 'new': True})
    multi = bool(st.get('levels'))
    for t in st['tokens']:
        if not (multi and t.get('level', 'main') != 'main'): t['x'] += ox; t['y'] += oy   # other levels keep their squares
    for k in st.get('links', []): k['x'] += ox; k['y'] += oy
    if multi: _shift_arrivals(st, 'main', ox, oy)
    for l in st.get('labels', []): l['x'] += ox; l['y'] += oy
    for t in sec.get('tokens', []): t['x'] += dx + ox; t['y'] += dy + oy; st['tokens'].append(t)
    for l in sec.get('labels', []): l['x'] += dx + ox; l['y'] += dy + oy; st.setdefault('labels', []).append(l)
    st['map'] = [''.join(r) for r in g]; st['sections'] = secs
    return ox, oy

def _shift_arrivals(st, level, ox, oy):   # links on other levels that land on squares of the shifted level
    for l in [st] + list(st.get('levels') or []):
        for k in l.get('links', []) if l is not st or level != 'main' else []:
            if k.get('to') == level and 'tx' in k: k['tx'] += ox; k['ty'] += oy

def col(x): return (chr(64 + x // 26) if x >= 26 else '') + chr(65 + x % 26)

if __name__ == '__main__':
    args = sys.argv[1:]; level = None
    if '--level' in args: i = args.index('--level'); level = args[i + 1]; del args[i:i + 2]
    if len(args) != 3: sys.exit(__doc__)
    st, sec = json.load(open(args[0])), json.load(open(args[1]))
    ox, oy = extend(st, sec, level)
    if level and level != 'main':
        L = next(l for l in st['levels'] if l['id'] == level)
        json.dump(st, open(args[2], 'w'), indent=1)
        print(f'level {level}: {len(L["map"][0])} x {len(L["map"])} squares, sections: ' + ', '.join(s['name'] for s in L['sections']))
        if ox or oy: print(f'Old {L.get("tag") or L["name"]} squares renamed: old A1 is now {col(ox)}{1 + oy} (shift +{ox} columns, +{oy} rows).')
        sys.exit(0)
    json.dump(st, open(sys.argv[3], 'w'), indent=1)
    print(f'{len(st["map"][0])} x {len(st["map"])} squares, sections: ' + ', '.join(s['name'] for s in st['sections']))
    if ox or oy: print(f'Old squares renamed: old A1 is now {col(ox)}{1 + oy} (shift +{ox} columns, +{oy} rows).')
