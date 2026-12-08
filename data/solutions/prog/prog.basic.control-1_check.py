a = list(range(16)) + [0] * (64 - 16)
c = 1
for i in range(1, 4):
    for j in range(16):
        a[j] = a[j] + a[j + c]
    c *= 2

assert (a[0], a[5], a[14]) == (28, 68, 29), (a[0], a[5], a[14])

# Independent verification via window-of-8 sum
orig = list(range(16)) + [0] * (64 - 16)
for idx in (0, 5, 14):
    assert a[idx] == sum(orig[idx:idx + 8])

print("OK prog.basic.control-1")
