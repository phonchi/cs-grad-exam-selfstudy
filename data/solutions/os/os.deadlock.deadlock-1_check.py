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

print("OK os.deadlock.deadlock-1")
