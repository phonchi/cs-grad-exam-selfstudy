# Bounded closure test to verify generated elements in [-20, 20]
S = {2}
BOUND = 20
changed = True
while changed:
    changed = False
    snapshot = list(S)
    for x in snapshot:
        for y in snapshot:
            for z in (x + y, x - y):
                if -BOUND <= z <= BOUND and z not in S:
                    S.add(z)
                    changed = True

expected = set(range(-BOUND, BOUND + 1, 2))
assert S == expected
print("OK dm.set.set-2")
