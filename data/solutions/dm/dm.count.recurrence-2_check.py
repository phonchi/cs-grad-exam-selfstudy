from fractions import Fraction

a = [1]
for n in range(1, 25):
    a.append(3 * a[n - 1] + n)

for n in range(25):
    closed = Fraction(7 * (3**n) - 2 * n - 3, 4)
    assert closed == a[n]

print("OK dm.count.recurrence-2")
