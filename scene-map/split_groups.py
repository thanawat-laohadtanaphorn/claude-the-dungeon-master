"""One token per creature (Thanawat, Dec 5: no group tokens, as on a real D&D grid).
python3 split_groups.py state.json [out.json]
Turns every token with "count" > 1 into that many single tokens. Member 1 keeps the group's square; the others take
the nearest free squares the creature can stand on (all of its squares, for Large and bigger) (not blocking terrain, not unmapped, not another living token's).
Members are named from the group's "member" field if set (e.g. "Grey Hound" -> "Grey Hound 1"), else from its
short_name/name. The group's id in the turn order, "active" and "selected" is replaced by its members' ids.
CHECK the placement against the story before publishing; move any member the fiction puts elsewhere."""
import json, sys
from collections import deque
src = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else src
st = json.load(open(src)); M, T = st['map'], st['terrain']
def standable(x, y):
    if not (0 <= y < len(M) and 0 <= x < len(M[y])): return False
    c = M[y][x]; return c != ' ' and (T.get(c) or {}).get('move') != 'block'
taken = {(x, y) for t in st['tokens'] if not t.get('down') and 'x' in t for x in range(t['x'], t['x'] + t.get('size', 1)) for y in range(t['y'], t['y'] + t.get('size', 1))}
def fits(x, y, n):   # every square of an n x n creature is free and standable
    return all((x + i, y + j) not in taken and standable(x + i, y + j) for i in range(n) for j in range(n))
def cover(x, y, n): return {(x + i, y + j) for i in range(n) for j in range(n)}
def nearest(x0, y0, sz=1):
    seen, q = {(x0, y0)}, deque([(x0, y0)])
    while q:
        x, y = q.popleft()
        if fits(x, y, sz): return x, y
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                n = (x + dx, y + dy)
                if n not in seen and 0 <= n[1] < len(M) and 0 <= n[0] < len(M[0]): seen.add(n); q.append(n)
    sys.exit(f'no free square near {x0},{y0}')
def sq(x, y): return (chr(64 + x // 26) if x >= 26 else '') + chr(65 + x % 26) + str(y + 1)
new, ids = [], {}
for t in st['tokens']:
    n = t.get('count', 1) or 1
    if n <= 1: t.pop('count', None); new.append(t); continue
    base = t.get('member') or t.get('short_name') or t['name']; ids[t['id']] = []
    sz = t.get('size', 1); taken -= cover(t['x'], t['y'], sz)
    for i in range(1, n + 1):
        m = {k: v for k, v in t.items() if k not in ('count', 'member')}
        m['id'] = f"{t['id']}{i}"; m['name'] = m['short_name'] = f'{base} {i}'; m['short'] = (t.get('short', base[:2]) or base[:2])[:1] + str(i)
        m['x'], m['y'] = (t['x'], t['y']) if i == 1 and fits(t['x'], t['y'], sz) else nearest(t['x'], t['y'], sz)
        if not t.get('down'): taken |= cover(m['x'], m['y'], sz)
        ids[t['id']].append(m['id']); new.append(m)
        print(f"{m['id']}: {m['name']} at {sq(m['x'], m['y'])}", file=sys.stderr)
st['tokens'] = new
if 'order' in st: st['order'] = [x for i in st['order'] for x in ids.get(i, [i])]
for k in ('active', 'selected'):
    if st.get(k) in ids: st[k] = ids[st[k]][0]
json.dump(st, open(out, 'w'), indent=1, ensure_ascii=False)
