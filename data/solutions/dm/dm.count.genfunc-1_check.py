import sympy as sp

x = sp.Symbol('x')
G = (2 - 3*x + 2*x**2) / ((1 - x) * (1 - 2*x))
G_alt = 1 + 2 / (1 - 2*x) - 1 / (1 - x)
assert sp.simplify(G - G_alt) == 0

series = sp.series(G, x, 0, 10).removeO()
coeffs = [series.coeff(x, n) for n in range(10)]

# Generate sequence directly from recurrence
seq = [2, 3]
for _ in range(8):
    seq.append(2 * seq[-1] + 1)

assert seq[:6] == [2, 3, 7, 15, 31, 63]
assert coeffs == seq
print("OK dm.count.genfunc-1")
