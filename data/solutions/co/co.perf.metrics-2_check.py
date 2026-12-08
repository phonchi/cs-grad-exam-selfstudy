from fractions import Fraction

f = Fraction(30, 100)
s_fp = Fraction(5, 1)
speedup = Fraction(1, 1) / ((1 - f) + f / s_fp)

assert speedup == Fraction(25, 19), f"Unexpected: {speedup}"
assert abs(float(speedup) - 1.3157894736842106) < 1e-12
print("OK co.perf.metrics-2")
