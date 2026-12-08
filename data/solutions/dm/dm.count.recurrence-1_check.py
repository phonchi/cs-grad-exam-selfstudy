a = [0]
for n in range(1, 21):
    a.append(2 * a[n - 1] + 1)

assert a[0] == 0
assert a[1] == 1
assert a[2] == 3
assert a[3] == 7
for n in range(21):
    assert a[n] == 2**n - 1
print("OK dm.count.recurrence-1")
