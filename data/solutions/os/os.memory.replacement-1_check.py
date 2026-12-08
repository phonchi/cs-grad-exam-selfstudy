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
print("OK os.memory.replacement-1")
