import sympy as sp

R = sp.Matrix([
    [1, -1, 0, -2, 0, 2],
    [0, 0, 1, 3, 0, -4],
    [0, 0, 0, 0, 1, 1],
])
A = sp.Matrix([
    [1, -1, 1, 1, 1, -1],
    [0, 0, 2, 6, 1, -7],
    [1, -1, 0, -2, 1, 3],
])

assert A.col(1) == sp.Matrix([-1, 0, -1])
assert A.col(3) == sp.Matrix([1, 6, -2])
assert A.col(5) == sp.Matrix([-1, -7, 3])
assert A.rref()[0] == R

P = sp.Matrix.hstack(A.col(0), A.col(2), A.col(4))
assert P.det() != 0
assert P * R == A
print("OK la.system.elim-2")
