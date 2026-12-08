import sympy as sp

M = sp.Matrix([
    [8, -3, 13],
    [-2, 9, -1],
    [1, 11, 2],
    [-4, 6, 4],
])
b = sp.Matrix([1, 1, 1, 1])
aug = M.row_join(b)

assert M.rank() == 3
assert aug.rank() == 4
assert aug.det() == 372
assert aug.det() != 0
print("OK la.space.space-1")
