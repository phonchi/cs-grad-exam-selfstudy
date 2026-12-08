import sympy as sp

v = sp.Matrix([3, 1, 0]) / sp.sqrt(10)
w = sp.Matrix([0, -2, 1]) / sp.sqrt(5)

s2 = sp.sqrt(2)
Q = sp.Matrix([
    [0, 0, 1],
    [-7 * s2 / 10, s2 / 10, 0],
    [s2 / 10, 7 * s2 / 10, 0],
])

assert sp.simplify(Q.T * Q) == sp.eye(3)
assert sp.simplify(Q * v - w) == sp.zeros(3, 1)
print("OK la.ortho.inner-2")
