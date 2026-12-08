import sympy as sp

r = sp.Symbol('r', real=True)
A = sp.Matrix([
    [r**2 - 2, -r, 1],
    [-r, 1, 0],
    [3 - r**2, r, -1],
])
A_inv = sp.Matrix([
    [1, 0, 1],
    [r, 1, r],
    [3, r, 2],
])

assert sp.simplify(A.det()) == -1
assert sp.simplify(A * A_inv) == sp.eye(3)
assert sp.simplify(A_inv * A) == sp.eye(3)
print("OK la.system.matrix-1")
