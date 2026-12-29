import itertools

alloc = [
    (3, 0, 1, 4),  # P0
    (2, 2, 1, 0),  # P1
    (3, 1, 2, 1),  # P2
    (0, 5, 1, 0),  # P3
    (4, 2, 1, 2),  # P4
]
max_req = [
    (5, 1, 1, 7),  # P0
    (3, 2, 1, 1),  # P1
    (3, 3, 2, 1),  # P2
    (4, 6, 1, 2),  # P3
    (6, 3, 2, 5),  # P4
]
avail = (0, 3, 0, 1)

need = [tuple(m - a for m, a in zip(mx, al)) for mx, al in zip(max_req, alloc)]
assert need == [
    (2, 1, 0, 3),
    (1, 0, 0, 1),
    (0, 2, 0, 0),
    (4, 1, 0, 2),
    (2, 1, 1, 3),
]

# Exhaustively test all 5! permutations for any valid safe sequence
safe_seqs = []
for perm in itertools.permutations(range(5)):
    work = list(avail)
    ok = True
    for p in perm:
        if all(need[p][r] <= work[r] for r in range(4)):
            for r in range(4):
                work[r] += alloc[p][r]
        else:
            ok = False
            break
    if ok:
        safe_seqs.append(perm)

assert len(safe_seqs) == 0

# Verify greedy trace P2 -> P1 -> P3 ends at Work = (5, 11, 4, 2)
work = list(avail)
for p in [2, 1, 3]:
    assert all(need[p][r] <= work[r] for r in range(4))
    work = [work[r] + alloc[p][r] for r in range(4)]
assert tuple(work) == (5, 11, 4, 2)
assert not all(need[0][r] <= work[r] for r in range(4))
assert not all(need[4][r] <= work[r] for r in range(4))

# 圖上的數字要和答案一致
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/site"))
from figure_blocks import blocks
figs = blocks(__file__.replace("_check.py", ".md"), "解答")
rows = figs[0][2]
cells = lambda row: [c.strip() for c in row.split("|")[1].split(",")]
vec = [tuple(int(v.rstrip("!")) for v in cells(r)) for r in rows]
w = avail
assert vec[0] == w
for k, p in enumerate((2, 1, 3), 1):
    w = tuple(a + b for a, b in zip(w, alloc[p]))
    assert rows[k].startswith(f"P{p} ") and vec[k] == w
assert vec[4] == need[0] and vec[5] == need[4]

print("OK os.deadlock.deadlock-1")
