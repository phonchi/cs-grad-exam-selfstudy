num = [[6, 5, 4], [3, 2, 1]]

# Option (a): p iterates over row indices 0..1 (p <= num + 1), setting (*p)[2] = 0
for row_idx in range(0, 2):
    num[row_idx][2] = 0

flat = [x for row in num for x in row]
assert flat == [6, 5, 0, 3, 2, 0], f"Unexpected result: {flat}"
print("OK prog.memory.pointers-1")
