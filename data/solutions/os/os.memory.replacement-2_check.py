refs = [1, 2, 7, 3, 7, 0, 8, 4, 0, 4, 0, 4, 3, 4, 3, 6, 5, 0, 2, 6, 1, 2, 0]
cap = 3

frames = [None] * cap
last_used = {}
history = []
faults = 0

for step, p in enumerate(refs, 1):
    if p not in frames:
        faults += 1
        if None in frames:
            idx = frames.index(None)
            frames[idx] = p
        else:
            victim = min(frames, key=lambda x: last_used[x])
            idx = frames.index(victim)
            frames[idx] = p
    last_used[p] = step
    history.append(list(frames))

expected_history = [
    [1, None, None],
    [1, 2, None],
    [1, 2, 7],
    [3, 2, 7],
    [3, 2, 7],
    [3, 0, 7],
    [8, 0, 7],
    [8, 0, 4],
    [8, 0, 4],
    [8, 0, 4],
    [8, 0, 4],
    [8, 0, 4],
    [3, 0, 4],
    [3, 0, 4],
    [3, 0, 4],
    [3, 6, 4],
    [3, 6, 5],
    [0, 6, 5],
    [0, 2, 5],
    [0, 2, 6],
    [1, 2, 6],
    [1, 2, 6],
    [1, 2, 0],
]

assert len(refs) == 23
assert history == expected_history
assert faults == 15
print("OK os.memory.replacement-2")
