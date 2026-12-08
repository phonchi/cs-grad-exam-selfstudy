import sympy as sp

Sigma = sp.Matrix([
    [3, 1, 0],
    [1, 3, 0],
    [0, 0, 2],
])

s2 = sp.sqrt(2)
W_pca = sp.Matrix([
    [1 / (2 * s2), 1 / (2 * s2), 0],
    [sp.Rational(1, 2), -sp.Rational(1, 2), 0],
    [0, 0, 1 / s2],
])

W_zca = sp.Matrix([
    [(1 + s2) / 4, (1 - s2) / 4, 0],
    [(1 - s2) / 4, (1 + s2) / 4, 0],
    [0, 0, 1 / s2],
])

assert sp.simplify(W_pca * Sigma * W_pca.T) == sp.eye(3)
assert sp.simplify(W_zca * Sigma * W_zca.T) == sp.eye(3)
assert sp.simplify(W_zca - W_zca.T) == sp.zeros(3, 3)
print("OK la.sym.spectral-1")
