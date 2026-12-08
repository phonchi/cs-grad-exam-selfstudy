import sympy as sp

c = sp.Symbol('c')
A = sp.Matrix([
    [c, 0, 0],
    [2, -3, 2],
    [-3, 0, -1],
])

lam = sp.Symbol('lambda')
cp = sp.factor(A.charpoly(lam).as_expr())
assert sp.simplify(cp - (lam - c) * (lam + 3) * (lam + 1)) == 0

# For c = -3 and c = -1, check not diagonalizable
for val in [-3, -1]:
    M = A.subs(c, val)
    assert not M.is_diagonalizable()
    assert (M - val * sp.eye(3)).rank() == 2

# For other sample values, check diagonalizable
for val in [-5, 0, 1, 2]:
    M = A.subs(c, val)
    assert M.is_diagonalizable()

print("OK la.eigen.diag-2")
