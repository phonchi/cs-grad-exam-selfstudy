import sympy as sp

A = sp.Matrix([
    [1, 0, 2, 1],
    [2, 1, 0, -1],
    [3, 0, 2, 1],
    [4, 1, 0, -1],
])

assert A.rank() == 3
assert A.det() == 0
v2, v3, v4 = A.col(1), A.col(2), A.col(3)
assert -v2 + sp.Rational(1, 2) * v3 == v4
print("OK la.space.space-2")
