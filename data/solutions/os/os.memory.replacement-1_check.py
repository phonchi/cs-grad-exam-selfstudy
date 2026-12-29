refs = [7, 2, 3, 1, 2, 5, 3, 4, 6, 7, 7, 1, 0, 5, 4, 6, 2, 3, 0, 1]
cap = 3

frames = [None] * cap
last_used = {}
faults = 0
hits = []

for step, p in enumerate(refs, 1):
    if p in frames:
        hits.append((step, p))
    else:
        faults += 1
        if None in frames:
            idx = frames.index(None)
            frames[idx] = p
        else:
            victim = min(frames, key=lambda x: last_used[x])
            idx = frames.index(victim)
            frames[idx] = p
    last_used[p] = step

assert len(refs) == 20
assert faults == 18
assert hits == [(5, 2), (11, 7)]
assert frames == [1, 3, 0]

# 圖上的數字要和答案一致
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/site"))
from figure_blocks import blocks
figs = blocks(__file__.replace("_check.py", ".md"), "解答")
rows = figs[0][2]
cells = lambda row: [c.strip() for c in row.split("|")[1].split(",")]
top = [c for f in figs for c in cells(f[2][0])]
out = [c for f in figs for c in cells(f[2][3])]
kept = [[c for f in figs for c in cells(f[2][i])] for i in range(3)]
assert [int(c[:-1]) for c in top] == refs and sum(c.endswith("!") for c in top) == faults
assert [(i, int(c[:-1])) for i, c in enumerate(top, 1) if c.endswith("*")] == hits
assert sum(c != "_" for c in out) == faults - cap
assert {int(k[-1].rstrip("!*")) for k in kept} == set(frames)

print("OK os.memory.replacement-1")
