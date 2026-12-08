import sympy as sp

for n in [1, 2, 4, 6]:
    # P_{A <- B}: column i is [v_i]_A (1s from row i to n)
    P = sp.Matrix(n, n, lambda r, c: 1 if r >= c else 0)
    a = sp.Matrix(sp.symbols(f'a1:{n+1}'))
    b = P.inv() * a
    expected = sp.Matrix([a[0]] + [a[j] - a[j - 1] for j in range(1, n)])
    assert sp.simplify(b - expected) == sp.zeros(n, 1)

print("OK la.space.transform-2")
