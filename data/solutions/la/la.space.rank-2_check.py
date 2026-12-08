import sympy as sp

A = sp.Matrix([
    [1, -2, 1],
    [3, -5, 5],
    [5, -9, 7],
    [0, 0, 0],
])

assert A.rank() == 2
ns = A.nullspace()
assert len(ns) == 1
assert ns[0] == sp.Matrix([-5, -2, 1])
assert A * sp.Matrix([-5, -2, 1]) == sp.zeros(4, 1)
print("OK la.space.rank-2")
