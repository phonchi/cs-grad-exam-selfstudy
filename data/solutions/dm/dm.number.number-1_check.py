sols = []
for y in range(0, 1274 // 16 + 1):
    rem = 1274 - 16 * y
    if rem % 10 == 0:
        x = rem // 10
        sols.append((x, y))

parametric = [(121 - 8 * t, 4 + 5 * t) for t in range(16)]
assert sols == parametric
assert len(sols) == 16

totals = [x + y for x, y in sols]
assert min(totals) == 80
assert max(totals) == 125
assert (1, 79) in sols and (121, 4) in sols
print("OK dm.number.number-1")
