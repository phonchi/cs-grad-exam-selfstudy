import sympy as sp

d, p, L, R = sp.symbols("d p L R", positive=True)
d_prop = d / p
d_trans = L / R

# Sanity check with concrete values: d = 2000 km = 2e6 m, p = 2e8 m/s, L = 8000 bits, R = 1e6 bps
subs = {d: 2_000_000, p: 200_000_000, L: 8_000, R: 1_000_000}
assert sp.Rational(d_prop.subs(subs)) == sp.Rational(1, 100)   # 0.01 s = 10 ms
assert sp.Rational(d_trans.subs(subs)) == sp.Rational(8, 1000) # 0.008 s = 8 ms
assert sp.simplify(d_prop - d / p) == 0
assert sp.simplify(d_trans - L / R) == 0
print("OK net.basic.performance-1")
