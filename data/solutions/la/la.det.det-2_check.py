import sympy as sp

A = sp.Matrix([
    [3, 4, 0, 0, 0],
    [2, 5, 0, 0, 0],
    [0, -9, 2, 0, 0],
    [4, 5, 0, 6, -7],
    [-2, 0, -6, -13, 16],
])

B1 = A[0:2, 0:2]
B2 = A[2:3, 2:3]
B3 = A[3:5, 3:5]

assert B1.det() == 7
assert B2.det() == 2
assert B3.det() == 5
assert A.det() == B1.det() * B2.det() * B3.det() == 70
print("OK la.det.det-2")
