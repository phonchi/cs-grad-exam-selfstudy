from fractions import Fraction

cpi_a = Fraction(1, 1)
cpi_b = Fraction(1, 1) + Fraction(40, 100) * 1
freq_ratio_b_over_a = Fraction(105, 100)

# T_B / T_A = (cpi_b / freq_b) / (cpi_a / freq_a) = (cpi_b / cpi_a) / (freq_b / freq_a)
speedup_a_over_b = (cpi_b / cpi_a) / freq_ratio_b_over_a

assert cpi_b == Fraction(7, 5)
assert speedup_a_over_b == Fraction(4, 3), f"Unexpected: {speedup_a_over_b}"
assert speedup_a_over_b > 1  # Machine A is faster
print("OK co.datapath.pipeline-1")
