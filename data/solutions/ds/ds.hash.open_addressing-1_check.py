M = 20
table = [None] * M
keys = [8, 38, 3, 5, 28, 18, 65, 83, 25]

for k in keys:
    h1 = k % M
    h2 = (k % 7) + 1
    placed = False
    for i in range(M):
        idx = (h1 + i * h2) % M
        if table[idx] is None:
            table[idx] = k
            placed = True
            break
    assert placed, f"Could not insert {k}"

expected = {3: 3, 5: 5, 8: 8, 9: 28, 10: 83, 11: 65, 13: 18, 15: 25, 18: 38}
for idx in range(M):
    assert table[idx] == expected.get(idx), f"Mismatch at {idx}: {table[idx]} != {expected.get(idx)}"
print("OK ds.hash.open_addressing-1")
