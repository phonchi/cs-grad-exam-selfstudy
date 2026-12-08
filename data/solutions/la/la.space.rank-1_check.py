import sympy as sp

M = sp.Matrix([
    [1, -1, 0],
    [0, 1, -1],
    [-1, 0, 1],
])

assert M.rank() == 2
assert len(M.nullspace()) == 1
assert M.nullspace()[0] == sp.Matrix([1, 1, 1])
print("OK la.space.rank-1")
