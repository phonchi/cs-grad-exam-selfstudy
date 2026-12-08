M = 7
table = [None] * M
keys = [42, 21, 38, 62, 51, 18, 8]

for k in keys:
    h = (3 * k + 2) % M
    for i in range(M):
        idx = (h + i) % M
        if table[idx] is None:
            table[idx] = k
            break

assert table == [18, 51, 42, 21, 38, 8, 62], f"Unexpected: {table}"
print("OK ds.hash.open_addressing-2")
