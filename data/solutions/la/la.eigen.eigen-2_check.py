import sympy as sp

lam = sp.Symbol('lambda')

# Verify both candidate polynomials are realizable with dim(W_2) == 2
A1 = sp.diag(5, 5, -9, -9)
A2 = sp.Matrix([
    [5, 0, 0, 0],
    [0, -9, 0, 0],
    [0, 0, -9, 1],
    [0, 0, 0, -9],
])

p1 = sp.factor(A1.charpoly(lam).as_expr())
p2 = sp.factor(A2.charpoly(lam).as_expr())

assert p1 == (lam - 5)**2 * (lam + 9)**2
assert p2 == (lam - 5) * (lam + 9)**3
assert len((A1 + 9 * sp.eye(4)).nullspace()) == 2
assert len((A2 + 9 * sp.eye(4)).nullspace()) == 2

# Verify all integer pairs (m1, m2) with m1 >= 1, m2 >= 2, m1 + m2 == 4
valid_pairs = [(m1, 4 - m1) for m1 in range(1, 4) if 4 - m1 >= 2]
assert valid_pairs == [(1, 3), (2, 2)]
print("OK la.eigen.eigen-2")
