import sympy as sp

t = sp.Symbol('t')
M = sp.Matrix([
    [3 - t, 2, 0, 0, 0],
    [1, 4 - t, 0, 0, 0],
    [0, 0, 3 - t, 1, 0],
    [0, 0, 1, 3 - t, 0],
    [0, 0, 0, 0, 4 - t],
])

det_expr = sp.factor(M.det())
assert sp.simplify(det_expr - (-(t - 5) * (t - 4)**2 * (t - 2)**2)) == 0
roots = sorted(sp.solve(det_expr, t))
assert roots == [2, 4, 5]
print("OK la.det.det-1")
