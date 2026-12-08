import sympy as sp

x, y = sp.symbols('x y', real=True)
u = sp.Matrix([x, y])
P = sp.Matrix([
    [x**2, x*y],
    [x*y, y**2],
]) / (x**2 + y**2)

assert sp.simplify(P.T - P) == sp.zeros(2, 2)
assert sp.simplify(P * P - P) == sp.zeros(2, 2)
assert sp.simplify(P * u - u) == sp.zeros(2, 1)
assert sp.simplify(P * sp.Matrix([-y, x])) == sp.zeros(2, 1)
print("OK la.ortho.ls-2")
