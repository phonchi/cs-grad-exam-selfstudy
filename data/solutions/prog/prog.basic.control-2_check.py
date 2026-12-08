x = 3
n = 6
for i in range(1, n + 1):
    for j in range(1, n + 1):
        if i + j == 2:
            x += 3
        if i + j == 3:
            x += 4
        if i + j == 4:
            x += 5

assert x == 29, f"Expected 29, got {x}"
print("OK prog.basic.control-2")
