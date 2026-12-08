import sympy as sp

A = sp.Matrix([
    [3, 0, -3],
    [2, 0, 4],
    [-4, 0, 7],
])
B = sp.Matrix([
    [4, 0, -3, -7],
    [-6, 9, 9, 9],
    [7, -5, 10, 19],
    [-1, 2, 4, -1],
])

assert A.det() == 0
assert B.det() == -4008
assert B.rank() == 4
print("OK la.system.matrix-2")
