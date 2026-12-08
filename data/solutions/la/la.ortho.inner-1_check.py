import sympy as sp

x = sp.Symbol('x')
basis = [1, x, x**2, x**3]
A = sp.Matrix(4, 4, lambda i, j: sp.integrate(basis[i] * basis[j], (x, -1, 1)))

expected = sp.Matrix([
    [2, 0, sp.Rational(2, 3), 0],
    [0, sp.Rational(2, 3), 0, sp.Rational(2, 5)],
    [sp.Rational(2, 3), 0, sp.Rational(2, 5), 0],
    [0, sp.Rational(2, 5), 0, sp.Rational(2, 7)],
])

assert A == expected
# Verify <f, g> == [f]^T A [g] for arbitrary polynomials
c0, c1, c2, c3, d0, d1, d2, d3 = sp.symbols('c0:4 d0:4')
f = c0 + c1*x + c2*x**2 + c3*x**3
g = d0 + d1*x + d2*x**2 + d3*x**3
lhs = sp.integrate(f * g, (x, -1, 1))
rhs = (sp.Matrix([c0, c1, c2, c3]).T * A * sp.Matrix([d0, d1, d2, d3]))[0]
assert sp.simplify(lhs - rhs) == 0
print("OK la.ortho.inner-1")
