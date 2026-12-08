import sympy as sp

B = sp.Matrix([[1, 2], [1, 3]])
C = sp.Matrix([[1, -2], [-2, 5]])
A = C * B.inv()

expected = sp.Matrix([[5, -4], [-11, 9]])
assert A == expected
assert A * sp.Matrix([1, 1]) == sp.Matrix([1, -2])
assert A * sp.Matrix([2, 3]) == sp.Matrix([-2, 5])
print("OK la.space.transform-1")
