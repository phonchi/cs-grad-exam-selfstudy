import sympy as sp

A = sp.Matrix([
    [-1, 1, -1],
    [1, -1, -1],
    [-1, -1, -1],
])

s2, s3, s6 = sp.sqrt(2), sp.sqrt(3), sp.sqrt(6)
P = sp.Matrix([
    [1 / s3, 1 / s2, 1 / s6],
    [1 / s3, -1 / s2, 1 / s6],
    [-1 / s3, 0, 2 / s6],
])
D = sp.diag(1, -2, -2)

assert sp.simplify(P.T * P) == sp.eye(3)
assert sp.simplify(P * D * P.T - A) == sp.zeros(3, 3)
print("OK la.sym.spectral-2")
