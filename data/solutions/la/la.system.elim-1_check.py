import sympy as sp

x1, x2, h, k = sp.symbols('x1 x2 h k')

# Part (a)
A_a = sp.Matrix([[1, 3], [4, h]])
b_a = sp.Matrix([k, 8])
assert A_a.det() == h - 12
# Test all 3 regimes
assert len(sp.linsolve((A_a.subs(h, 12), b_a.subs(k, 3)), x1, x2)) == 0
assert len(sp.linsolve((A_a.subs(h, 10), b_a.subs(k, 2)), x1, x2)) == 1
sol_inf = sp.linsolve((A_a.subs(h, 12), b_a.subs(k, 2)), x1, x2)
assert len(sol_inf) == 1 and x2 in list(sol_inf)[0][0].free_symbols

# Part (b)
A_b = sp.Matrix([[-2, h], [6, k]])
b_b = sp.Matrix([1, -2])
assert A_b.det() == -2 * (k + 3 * h)
# When k = -3h, augmented matrix has rank 2 while coeff matrix has rank 1 -> always inconsistent
aug_b_deg = A_b.subs(k, -3 * h).row_join(b_b)
assert A_b.subs(k, -3 * h).rank() == 1
assert aug_b_deg.rank() == 2
# When k != -3h (e.g., h=1, k=0), unique solution
assert len(sp.linsolve((A_b.subs({h: 1, k: 0}), b_b), x1, x2)) == 1

print("OK la.system.elim-1")
