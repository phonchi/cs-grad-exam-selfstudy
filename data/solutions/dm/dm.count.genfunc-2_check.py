import sympy as sp
from math import comb

x = sp.Symbol('x')
G = sp.expand((3*x - 2)**3)

for n in range(10):
    coeff = int(G.coeff(x, n))
    expected = comb(3, n) * (3**n) * ((-2)**(3 - n)) if n <= 3 else 0
    assert coeff == expected

assert [int(G.coeff(x, n)) for n in range(6)] == [-8, 36, -54, 27, 0, 0]
print("OK dm.count.genfunc-2")
