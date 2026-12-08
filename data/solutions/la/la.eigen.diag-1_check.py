import sympy as sp

# Test on a nonsingular 3x3 matrix whose minimal polynomial has degree r = 2
# A = diag(2, 2, 5) has minimal polynomial (t - 2)(t - 5) = t^2 - 7t + 10
A = sp.Matrix([
    [2, 0, 0],
    [0, 2, 0],
    [0, 0, 5],
])
a1, a0 = -7, 10
I = sp.eye(3)
assert A**2 + a1 * A + a0 * I == sp.zeros(3, 3)

A_inv_formula = -sp.Rational(1, a0) * (A + a1 * I)
assert A_inv_formula == A.inv()

# Test on a non-diagonalizable nonsingular 3x3 matrix:
# B = [[3, 1, 0], [0, 3, 0], [0, 0, -1]], m(t) = (t-3)^2 (t+1) = t^3 - 5t^2 + 3t + 9
B = sp.Matrix([
    [3, 1, 0],
    [0, 3, 0],
    [0, 0, -1],
])
b2, b1, b0 = -5, 3, 9
assert B**3 + b2 * B**2 + b1 * B + b0 * I == sp.zeros(3, 3)
B_inv_formula = -sp.Rational(1, b0) * (B**2 + b2 * B + b1 * I)
assert B_inv_formula == B.inv()

print("OK la.eigen.diag-1")
